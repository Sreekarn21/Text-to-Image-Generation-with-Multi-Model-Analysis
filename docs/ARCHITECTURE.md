# Architecture and Design Documentation

## System Architecture

### High-Level Overview

```
┌─────────────────────────────────────────────────────┐
│              FastAPI REST API Server                 │
│            (Port 8000 by default)                    │
└────────┬────────────────────────────────┬────────────┘
         │                                │
    ┌────▼──────────────────┐    ┌───────▼──────────────┐
    │   Model Layer         │    │  API Layer           │
    │                       │    │                      │
    │ ┌─────────────────┐   │    │ ┌──────────────────┐ │
    │ │ Stable Diffusion│   │    │ │ Request Schemas  │ │
    │ │ Text→ Image     │   │    │ │ (Pydantic)       │ │
    │ └─────────────────┘   │    │ └──────────────────┘ │
    │                       │    │                      │
    │ ┌─────────────────┐   │    │ ┌──────────────────┐ │
    │ │ CLIP            │   │    │ │ Endpoints        │ │
    │ │ Image Analysis  │   │    │ │ /generate        │ │
    │ └─────────────────┘   │    │ │ /analyze         │ │
    │                       │    │ │ /segment         │ │
    │ ┌─────────────────┐   │    │ │ /probe           │ │
    │ │ SAM2            │   │    │ │ /visualize       │ │
    │ │ Segmentation    │   │    │ └──────────────────┘ │
    │ └─────────────────┘   │    │                      │
    └───────────────────────┘    │ ┌──────────────────┐ │
                                 │ │ Utils & Config   │ │
                                 │ │ Image conversion │ │
                                 │ │ Error handling   │ │
                                 │ └──────────────────┘ │
                                 └────────────────────────┘
```

## Core Components

### 1. Model Layer (`src/models/`)

#### StableDiffusionGenerator (`stable_diffusion.py`)
**Purpose**: Text-to-image generation

**Key Methods**:
- `__init__(model_id, device)`: Initialize pipeline
- `generate(prompt, steps, guidance_scale, height, width, seed)`: Generate single image
- `generate_batch(prompts, ...)`: Generate multiple images
- `clear_memory()`: Free GPU memory

**Dependencies**:
- `diffusers.StableDiffusionPipeline`
- `torch`
- `PIL.Image`

**Architecture**:
```
Text Prompt
    ↓
[Tokenizer] → [Text Encoder] → Embeddings
                                    ↓
              [Noise Scheduler] ← [UNet] ← [Latent Diffusion]
                                    ↓
                            [VAE Decoder]
                                    ↓
                              Generated Image
```

#### CLIPAnalyzer (`clip_analyzer.py`)
**Purpose**: Image-text analysis and classification

**Key Methods**:
- `__init__(model_id, device)`: Initialize model
- `analyze_image(image)`: Analyze image concepts
- `classify_image(image, labels, top_k)`: Classify against labels
- `probe_concepts(image, concepts)`: Check specific concepts
- `compare_images(image1, image2)`: Calculate similarity

**Concepts Analyzed**:
Default 19 categories: person, dog, cat, car, house, tree, flower, water, sky, mountain, building, food, animal, object, scene, outdoor, indoor, nature, urban

**Output Structure**:
```python
{
    "concepts": ["landscape", "mountain", ...],
    "confidence_scores": {
        "landscape": 0.95,
        "mountain": 0.92,
        ...
    }
}
```

#### SAM2Segmenter (`sam2_segmenter.py`)
**Purpose**: Instance segmentation

**Key Methods**:
- `__init__(model_id, device)`: Initialize segmenter
- `segment(image)`: Segment image into regions
- `segment_with_prompts(image, points, boxes)`: Guided segmentation
- `extract_region_images(image, masks)`: Extract regions
- `clear_memory()`: Free GPU memory

**Fallback Strategy**:
- Primary: SAM2 (requires installation from GitHub)
- Fallback: OpenCV edge detection + contour finding
- Note: Full SAM2 provides better results

### 2. API Layer (`src/api/`)

#### Schemas (`schemas.py`)
**Pydantic Models** for request/response validation:

**Request Models**:
- `GenerateRequest`: Image generation parameters
- `AnalyzeRequest`: Image analysis input
- `SegmentRequest`: Segmentation with prompts
- `ProbeRequest`: Concept checking
- `VisualizeRequest`: Visualization options

**Response Models**:
- `GenerateResponse`: Generation results
- `AnalyzeResponse`: Analysis results
- `CLIPAnalysisResponse`: CLIP analysis structure
- `SegmentationResponse`: Segmentation results
- `RegionalAnalysis`: Per-region CLIP analysis
- `ErrorResponse`: Error information

**Key Features**:
- Type validation
- Range constraints (e.g., num_steps: 1-100)
- Field descriptions for API docs
- Example values for testing

#### Utilities (`utils.py`)
**Image Processing**:
- `image_to_base64()`: PIL → base64
- `base64_to_image()`: base64 → PIL
- `save_image()`: Save to disk
- `create_segmentation_overlay()`: Visualization

**Identifiers**:
- `generate_request_id()`: Create unique UUID

### 3. Main API (`main.py`)

**Framework**: FastAPI with Uvicorn

**Endpoints**:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check |
| `/` | GET | Root/info |
| `/generate` | POST | Generate + analyze image |
| `/analyze` | POST | Analyze existing image |
| `/segment` | POST | Detailed segmentation |
| `/probe` | POST | Concept probing |
| `/visualize` | POST | Visualization |

**Lifecycle Management**:
```python
startup → load models → requests → shutdown → cleanup
```

### 4. Configuration (`config/`)

**Settings Class**:
- Environment variable loading
- Default values
- Type validation
- Model configurations

**Configuration Sources** (in order):
1. `.env` file
2. Environment variables
3. Default values in code

## Data Flow

### Text-to-Image Generation Flow

```
Client Request (POST /generate)
    ↓
[Validate] ← Request schemas
    ↓
[Generate Image] ← StableDiffusionGenerator
    ↓
[Analyze] ← CLIPAnalyzer
    ↓
[Segment] ← SAM2Segmenter
    ↓
[Format Response] ← Response schema
    ↓
Return JSON with base64 image
```

### Image Analysis Flow

```
Client Request (POST /analyze)
    ↓
[Decode] ← base64 → PIL Image
    ↓
[CLIP Analysis] ← CLIPAnalyzer.analyze_image()
    ↓
[Segmentation] ← SAM2Segmenter.segment()
    ↓
[Format Response] ← Response schema
    ↓
Return JSON results
```

## Model Integration Details

### Memory Management

**GPU Memory Allocation**:
```
Stable Diffusion: 6-8 GB
CLIP: 1-2 GB
SAM2: 2-4 GB
─────────────────────
Total: 9-14 GB
```

**Optimization Strategies**:
1. Float16 precision: ~50% memory reduction
2. Model offloading: Move unused models to CPU
3. Sequential processing: Process one request at a time
4. Memory cleanup: `clear_memory()` after requests

### Device Support

**Automatic Device Detection**:
```python
if settings.device == "cuda":
    if torch.cuda.is_available():
        device = "cuda"
    else:
        device = "cpu"  # Fallback
```

## Error Handling Strategy

### Error Hierarchy
```
Exception
├── ValidationError (400)
│   ├── Invalid base64
│   ├── Invalid prompt
│   └── Out of range parameters
├── RuntimeError (500)
│   ├── Model loading failure
│   ├── Generation failure
│   ├── CUDA OOM
│   └── Segmentation failure
└── TimeoutError (504)
    └── Request exceeds timeout
```

### Error Response Format
```json
{
    "error": "User-friendly message",
    "request_id": "UUID if available",
    "details": "Technical details for debugging"
}
```

## Performance Considerations

### Inference Speed Factors
1. **Model Complexity**: Larger models = slower inference
2. **Image Resolution**: Scales with 4th power (512² = 4× of 256²)
3. **Number of Steps**: Linear relationship
4. **Hardware**: GPU >> CPU
5. **Precision**: float16 < float32

### Typical Latencies (GPU RTX 3060)

| Operation | Time |
|-----------|------|
| Model load | 10-30s |
| Generate 256×256, 20 steps | 10s |
| Generate 512×512, 50 steps | 50-60s |
| CLIP analysis | 2-3s |
| SAM2 segmentation | 5-10s |
| **Total /generate endpoint** | 60-80s |

### Optimization Techniques

1. **Batch Processing**: Queue multiple requests
2. **Model Caching**: Keep models in memory
3. **Gradient Checkpointing**: Reduce memory with some speed loss
4. **Tensor Optimization**: Use optimized operations
5. **Preprocessing Cache**: Cache common operations

## Testing Strategy

### Unit Tests (`tests/test_models.py`)
- Model initialization
- Input validation
- Output structure
- Error handling

### Integration Tests (`tests/test_api.py`)
- Endpoint responses
- Request validation
- Error scenarios
- Data flow

### Test Coverage
- Core functionality: 80%+
- Edge cases: 60%+
- Error handling: 70%+

## Security Considerations

### Input Validation
- Prompt length limits (512 chars)
- Image size limits (256-1024px)
- Parameter range validation
- Base64 integrity checks

### Resource Protection
- Request timeout (300s default)
- Queue size limits (10 concurrent)
- Memory monitoring
- Graceful degradation

### API Security
- CORS enabled for flexibility
- No authentication (for local/trusted use)
- Error messages don't leak system info
- Logging for audit trail

## Deployment Architecture

### Development
```
Local Machine
├── Python venv
├── FastAPI dev server
└── GPU/CPU
```

### Docker (CPU)
```
Docker Container
├── Python 3.10
├── CPU-optimized deps
└── uvicorn on port 8000
```

### Docker (GPU)
```
NVIDIA Docker
├── CUDA 11.8 base
├── PyTorch with CUDA
└── uvicorn on port 8000
```

### Production (Proposed)
```
Load Balancer
├── API Instance 1 (uvicorn)
├── API Instance 2 (uvicorn)
└── API Instance N (uvicorn)
    ↓
Redis Cache (model outputs)
    ↓
GPU Cluster (shared models)
```

## Future Enhancements

1. **Model Variants**:
   - DALL-E 3 integration
   - Additional Stable Diffusion versions
   - Fine-tuned CLIP models

2. **Performance**:
   - Async request processing
   - Response caching
   - Model quantization
   - Multi-GPU support

3. **Features**:
   - Image inpainting
   - Image-to-image translation
   - Style transfer
   - 3D model generation

4. **Infrastructure**:
   - Kubernetes deployment
   - Distributed inference
   - Load balancing
   - Monitoring/alerting
