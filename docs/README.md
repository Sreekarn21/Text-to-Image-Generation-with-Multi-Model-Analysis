# Text-to-Image Generation Pipeline with Multi-Model Analysis

A comprehensive Python-based REST API for generating images from text descriptions using Stable Diffusion, analyzing them with CLIP, and performing instance segmentation using Meta's Segment Anything Model 2 (SAM2).

## Features

- **Text-to-Image Generation**: Generate high-quality images from natural language descriptions using Stable Diffusion
- **CLIP Analysis**: Automatically identify concepts and objects in images with confidence scores
- **Instance Segmentation**: Segment images using SAM2 to identify regions of interest
- **Concept Probing**: Check for specific concepts in images
- **Advanced Visualization**: Generate segmentation overlays and extract individual regions
- **Multi-GPU/CPU Support**: Works seamlessly on both GPU and CPU environments
- **RESTful API**: Easy-to-use HTTP endpoints for integration
- **Comprehensive Testing**: Unit and integration tests included

## Architecture

```
image_generator/
├── src/
│   ├── models/           # Model implementations
│   │   ├── stable_diffusion.py
│   │   ├── clip_analyzer.py
│   │   ├── sam2_segmenter.py
│   │   └── __init__.py
│   └── api/             # API layer
│       ├── schemas.py   # Request/response models
│       ├── utils.py     # Utility functions
│       └── __init__.py
├── config/              # Configuration
│   ├── settings.py
│   └── __init__.py
├── tests/              # Test suite
│   ├── test_models.py
│   ├── test_api.py
│   ├── test_utils.py
│   └── __init__.py
├── docs/               # Documentation
├── main.py            # FastAPI application
├── requirements.txt   # Python dependencies
├── .env.example      # Environment variables template
├── Dockerfile        # Docker configuration
└── README.md         # This file
```

## Installation

### Prerequisites

- Python 3.9+
- pip or conda
- CUDA 11.8+ (optional, for GPU support)

### Step 1: Clone/Setup Project

```bash
cd d:\college\Projects\image_generator
```

### Step 2: Create Virtual Environment

**Using venv:**
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On Linux/Mac
source venv/bin/activate
```

**Using conda:**
```bash
conda create -n image_gen python=3.10
conda activate image_gen
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment

Copy the example environment file and configure:

```bash
cp .env.example .env
```

Edit `.env`:
```
API_HOST=0.0.0.0
API_PORT=8000
DEVICE=cuda  # or 'cpu' for CPU-only
COMPUTE_TYPE=float32  # or float16 for lower memory
```

### Step 5: Run the Application

```bash
python main.py
```

The API will start at `http://localhost:8000`

- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## API Endpoints

### Health Check

**GET** `/health`

Check if the API is running and models are loaded.

```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "device": "cuda",
  "models_loaded": true
}
```

### Generate Image (Required)

**POST** `/generate`

Generate an image from a text prompt with CLIP analysis and segmentation.

**Request:**
```json
{
  "prompt": "A serene landscape with mountains and a lake at sunset",
  "num_inference_steps": 50,
  "guidance_scale": 7.5,
  "height": 512,
  "width": 512,
  "seed": null
}
```

**Parameters:**
- `prompt` (string, required): Text description for image generation (max 512 chars)
- `num_inference_steps` (int): Denoising steps 1-100 (default: 50)
- `guidance_scale` (float): Classifier-free guidance 1.0-20.0 (default: 7.5)
- `height` (int): Image height 256-1024 (default: 512)
- `width` (int): Image width 256-1024 (default: 512)
- `seed` (int, optional): Random seed for reproducibility

**Response:**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "generated_image": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAY...",
  "clip_analysis": {
    "concepts": ["landscape", "mountain", "sunset", "water"],
    "confidence_scores": {
      "landscape": 0.95,
      "mountain": 0.92,
      "sunset": 0.88,
      "water": 0.85
    }
  },
  "basic_segmentation": {
    "num_regions": 3,
    "polygons": [
      [[0, 0], [256, 0], [256, 128], [0, 128]],
      [[0, 128], [256, 128], [256, 256], [0, 256]]
    ]
  }
}
```

### Analyze Image (Required)

**POST** `/analyze`

Analyze an existing image with CLIP and SAM2.

**Request:**
```json
{
  "image_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAY..."
}
```

**Response:**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "clip_analysis": {
    "concepts": ["dog", "animal", "outdoors"],
    "confidence_scores": {
      "dog": 0.94,
      "animal": 0.90,
      "outdoors": 0.87
    }
  },
  "segmentation": {
    "num_regions": 2,
    "polygons": [...]
  }
}
```

### Segment Image (Optional)

**POST** `/segment`

Perform detailed segmentation with optional point or box prompts.

**Request:**
```json
{
  "image_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAY...",
  "points": [[100, 100], [200, 200]],
  "boxes": [[50, 50, 150, 150]]
}
```

**Response:**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "segmentation": {
    "num_regions": 2,
    "polygons": [...]
  }
}
```

### Probe Concepts (Optional)

**POST** `/probe`

Check for specific concepts in an image.

**Request:**
```json
{
  "image_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAY...",
  "concepts": ["dog", "cat", "person", "car"]
}
```

**Response:**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "concepts": ["dog", "cat", "person", "car"],
  "global_analysis": {
    "concepts": ["dog", "person"],
    "confidence_scores": {
      "dog": 0.92,
      "cat": 0.15,
      "person": 0.08,
      "car": 0.02
    }
  }
}
```

### Visualize Results (Optional)

**POST** `/visualize`

Generate visualization of segmentation results.

**Request:**
```json
{
  "image_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAY..."
}
```

**Response:**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "original_image": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAY...",
  "segmentation": {
    "num_regions": 3,
    "polygons": [...]
  }
}
```

## GPU/CPU Configuration

### GPU Setup

**Requirements:**
- NVIDIA GPU with CUDA 11.8+
- cuDNN 8.0+
- NVIDIA CUDA Toolkit

**Installation (Windows):**
```bash
# CUDA and cuDNN are usually pre-installed with torch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

**Configuration (.env):**
```
DEVICE=cuda
COMPUTE_TYPE=float32  # Better quality
# or
COMPUTE_TYPE=float16  # Lower memory usage
```

**Memory Requirements (GPU):**
- Stable Diffusion: 4-6 GB VRAM
- CLIP: 1-2 GB VRAM
- SAM2: 2-4 GB VRAM
- **Total: 8-10 GB VRAM minimum**

### CPU Setup

**Advantages:**
- No special hardware required
- Works on any machine

**Disadvantages:**
- Slower inference (10-50x slower than GPU)
- Higher memory usage

**Configuration (.env):**
```
DEVICE=cpu
COMPUTE_TYPE=float32
```

**Memory Requirements (CPU):**
- RAM: 16+ GB recommended
- Swap space: 8+ GB recommended

## Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_api.py -v

# Run with coverage
pytest --cov=src --cov=main

# Run unit tests only (skip slow integration tests)
pytest -m "not slow"
```

## Docker Deployment

### Build Docker Image

```bash
# Build for GPU
docker build -t image-generator:gpu -f Dockerfile.gpu .

# Build for CPU
docker build -t image-generator:cpu -f Dockerfile.cpu .
```

### Run Docker Container

```bash
# GPU (requires nvidia-docker)
docker run --gpus all -p 8000:8000 image-generator:gpu

# CPU
docker run -p 8000:8000 image-generator:cpu

# With custom environment
docker run -p 8000:8000 \
  -e DEVICE=cpu \
  -e API_PORT=8000 \
  image-generator:cpu
```

### Docker Compose

```bash
docker-compose up  # Starts with default GPU config
```

## Performance Optimization

### For GPU

1. **Use float16 precision** (saves 50% VRAM):
   ```
   COMPUTE_TYPE=float16
   ```

2. **Reduce inference steps**:
   ```json
   "num_inference_steps": 20  // Fast generation
   "num_inference_steps": 50  // Balanced
   "num_inference_steps": 100 // High quality
   ```

3. **Optimize batch processing**:
   - Process multiple images sequentially
   - The API queues requests automatically

### For CPU

1. **Use smaller models**:
   - Quantized versions of models
   - Distilled models (smaller size)

2. **Reduce image size**:
   ```json
   "height": 256,
   "width": 256
   ```

3. **Increase timeout**:
   ```
   REQUEST_TIMEOUT=600  # seconds
   ```

## Troubleshooting

### Out of Memory (OOM)

**GPU:**
```
# Reduce precision
COMPUTE_TYPE=float16

# Or reduce image size
height: 256, width: 256
```

**CPU:**
- Increase swap space
- Reduce prompt length
- Use smaller inference steps

### Models Not Loading

```bash
# Clear cache and reinstall
pip cache purge
pip install -r requirements.txt --force-reinstall

# Check CUDA availability
python -c "import torch; print(torch.cuda.is_available())"
```

### Slow Inference

1. Verify GPU is being used:
   ```bash
   nvidia-smi  # Check GPU utilization
   ```

2. Check if models are cached properly
3. Reduce inference steps for faster generation

## API Response Examples

### Example 1: Generate and Analyze Landscape

```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A peaceful mountain landscape with a clear blue sky and pine trees",
    "num_inference_steps": 50,
    "guidance_scale": 7.5,
    "height": 512,
    "width": 512
  }'
```

### Example 2: Analyze Uploaded Image

```bash
# First, convert image to base64
python -c "
import base64
with open('photo.jpg', 'rb') as f:
    b64 = base64.b64encode(f.read()).decode()
    print(b64)
" > image_b64.txt

# Then analyze
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d "{\"image_base64\": \"$(cat image_b64.txt)\"}"
```

### Example 3: Concept Probing

```bash
curl -X POST "http://localhost:8000/probe" \
  -H "Content-Type: application/json" \
  -d '{
    "image_base64": "...",
    "concepts": ["person", "dog", "outdoor", "sunny", "happy"]
  }'
```

## Configuration Reference

### Environment Variables (.env)

| Variable | Default | Description |
|----------|---------|-------------|
| `API_HOST` | `0.0.0.0` | API host address |
| `API_PORT` | `8000` | API port |
| `DEVICE` | `cuda` | Computation device (`cuda` or `cpu`) |
| `COMPUTE_TYPE` | `float32` | Precision (`float32` or `float16`) |
| `STABLE_DIFFUSION_MODEL` | `runwayml/stable-diffusion-v1-5` | SD model ID |
| `CLIP_MODEL` | `openai/clip-vit-base-patch32` | CLIP model ID |
| `SAM2_MODEL` | `facebook/sam2-hiera-large` | SAM2 model ID |
| `MAX_QUEUE_SIZE` | `10` | Maximum concurrent requests |
| `REQUEST_TIMEOUT` | `300` | Request timeout (seconds) |
| `MAX_PROMPT_LENGTH` | `512` | Maximum prompt length |
| `OUTPUT_DIR` | `./outputs` | Output directory |
| `SAVE_IMAGES` | `true` | Save generated images |

## Advanced Features

### SAM2 with Prompts

Generate segmentation using point or box prompts:

```bash
curl -X POST "http://localhost:8000/segment" \
  -H "Content-Type: application/json" \
  -d '{
    "image_base64": "...",
    "points": [[256, 256], [300, 300]],
    "boxes": [[100, 100, 400, 400]]
  }'
```

### Regional Analysis (Optional Enhancement)

Analyze each segmented region individually:
1. Segment the image using SAM2
2. Extract region images
3. Run CLIP analysis on each region
4. Aggregate results

## Contributing

Contributions are welcome! Areas for improvement:

- [ ] Add more model options (DALL-E, Midjourney API)
- [ ] Implement caching for repeated prompts
- [ ] Add batch processing endpoint
- [ ] Enhanced error handling and recovery
- [ ] Performance metrics and monitoring
- [ ] WebSocket support for real-time updates

## License

This project is provided as-is for educational purposes.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review test files for usage examples
3. Check API documentation at `/docs`

## Model Credits

- **Stable Diffusion**: [Stability AI](https://github.com/CompVis/stable-diffusion)
- **CLIP**: [OpenAI](https://github.com/openai/CLIP)
- **SAM2**: [Meta](https://github.com/facebookresearch/segment-anything-2)
