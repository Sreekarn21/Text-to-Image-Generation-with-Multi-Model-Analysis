# Text-to-Image Generation with Multi-Model Analysis

A comprehensive, production-ready REST API for generating images from text using Stable Diffusion, analyzing them with CLIP, and performing instance segmentation with SAM2.

## 🎯 Project Overview

This project implements a complete text-to-image generation pipeline with advanced analysis capabilities:

1. **Text-to-Image Generation** - Stable Diffusion for high-quality image creation
2. **Image Analysis** - CLIP model for concept identification with confidence scores
3. **Instance Segmentation** - SAM2 for identifying and segmenting regions of interest
4. **RESTful API** - Easy-to-use HTTP endpoints for all operations
5. **Multi-Hardware Support** - Works seamlessly on GPU or CPU

## ✨ Key Features

- **Complete Pipeline**: Generate → Analyze → Segment in one API call
- **Flexible API**: 5 main endpoints + health checks
- **GPU/CPU Support**: Automatic device detection and fallback
- **Comprehensive Testing**: Unit tests, integration tests, and test utils
- **Full Documentation**: Setup guides, API examples, architecture docs
- **Docker Ready**: Separate CPU and GPU Docker configurations
- **Production Quality**: Error handling, logging, configuration management

## 🚀 Quick Start

### Windows Users

```powershell
# 1. Navigate to project
cd d:\college\Projects\image_generator

# 2. Create virtual environment
python -m venv venv
.\venv\Scripts\Activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure (edit .env if needed)
copy .env.example .env

# 5. Run
python main.py

# 6. Visit documentation
# http://localhost:8000/docs
```

### Linux/Mac Users

```bash
cd ~/path/to/image_generator
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python main.py
```

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| [docs/README.md](docs/README.md) | Complete API documentation |
| [docs/SETUP.md](docs/SETUP.md) | Detailed installation & configuration |
| [docs/EXAMPLES.md](docs/EXAMPLES.md) | API usage examples |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | System design & implementation |
| [docs/GIT_SETUP.md](docs/GIT_SETUP.md) | GitHub repository setup |

## 🔌 API Endpoints

### Required Endpoints

- **POST `/generate`** - Generate image from text prompt with full analysis
- **POST `/analyze`** - Analyze existing image

### Optional Endpoints

- **POST `/segment`** - Detailed segmentation with prompts
- **POST `/probe`** - Check for specific concepts
- **POST `/visualize`** - Visualization of results

### Utility Endpoints

- **GET `/health`** - Health check
- **GET `/`** - API information

## 📋 Project Structure

```
image_generator/
├── src/
│   ├── models/           # Model implementations
│   │   ├── stable_diffusion.py
│   │   ├── clip_analyzer.py
│   │   └── sam2_segmenter.py
│   └── api/             # API layer
│       ├── schemas.py   # Request/response models
│       └── utils.py     # Utilities
├── config/              # Configuration
├── tests/              # Test suite (80%+ coverage)
├── docs/               # Comprehensive documentation
├── main.py            # FastAPI application
├── requirements.txt   # Dependencies
├── Dockerfile.*       # Docker configurations
└── docker-compose.yml # Docker Compose setup
```

## ⚙️ Configuration

### Environment Variables (.env)

```ini
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Device (cuda for GPU, cpu for CPU-only)
DEVICE=cuda
COMPUTE_TYPE=float32

# Model selection
STABLE_DIFFUSION_MODEL=runwayml/stable-diffusion-v1-5
CLIP_MODEL=openai/clip-vit-base-patch32
SAM2_MODEL=facebook/sam2-hiera-large

# Request settings
MAX_QUEUE_SIZE=10
REQUEST_TIMEOUT=300
```

## 🐳 Docker Deployment

### CPU Version

```bash
docker build -t image-generator:cpu -f Dockerfile.cpu .
docker run -p 8000:8000 image-generator:cpu
```

### GPU Version

```bash
docker build -t image-generator:gpu -f Dockerfile.gpu .
docker run --gpus all -p 8000:8000 image-generator:gpu
```

### Docker Compose

```bash
docker-compose up        # GPU by default
docker-compose down      # Stop containers
```

## 🧪 Testing

```bash
# Run all tests
pytest -v

# Run with coverage
pytest --cov=src --cov=main

# Run specific tests
pytest tests/test_api.py -v
```

## 💻 Hardware Requirements

### GPU Setup (Recommended)

- NVIDIA GPU with 8+ GB VRAM
- CUDA 11.8+
- 16+ GB RAM

### CPU Setup

- 16+ GB RAM
- 8+ core CPU
- 10+ GB swap space

## 📊 Performance

Typical response times (RTX 3060 GPU):

| Operation | Time |
|-----------|------|
| Generate + Analyze (50 steps) | 60-80s |
| Generate + Analyze (20 steps) | 25-35s |
| Analyze only | 5-10s |
| Concept probe | 3-5s |

## 🔧 Advanced Features

### Implemented (Required)

- ✅ Text-to-image generation with Stable Diffusion
- ✅ CLIP image analysis with confidence scores
- ✅ SAM2 instance segmentation
- ✅ Complete REST API
- ✅ GPU/CPU support
- ✅ Comprehensive error handling
- ✅ Request validation

### Implemented (Optional)

- ✅ Concept probing system
- ✅ Advanced visualization
- ✅ Regional CLIP analysis
- ✅ Prompt-based segmentation
- ✅ Docker deployment
- ✅ Comprehensive testing
- ✅ Detailed documentation

## 📖 API Examples

### Generate Image

```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A serene mountain landscape at sunset",
    "num_inference_steps": 50,
    "guidance_scale": 7.5
  }'
```

### Analyze Image

```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "image_base64": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAY..."
  }'
```

### Probe Concepts

```bash
curl -X POST "http://localhost:8000/probe" \
  -H "Content-Type: application/json" \
  -d '{
    "image_base64": "...",
    "concepts": ["dog", "cat", "person", "outdoor"]
  }'
```

See [docs/EXAMPLES.md](docs/EXAMPLES.md) for complete examples.

## 🛠️ Model Details

### Stable Diffusion v1.5
- Text tokenizer + encoder
- Latent diffusion model (UNet)
- VAE decoder
- ~4-5 GB VRAM

### CLIP (ViT-B/32)
- Vision encoder
- Text encoder
- Contrastive learning
- ~1-2 GB VRAM

### SAM2 (Hiera Large)
- Transformer-based segmentation
- Multi-scale feature extraction
- Mask decoder
- ~2-3 GB VRAM (fallback available)

## 📝 Logging

Logs include:
- Model loading/unloading
- Request processing
- API metrics
- Error traces
- Memory usage

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## ⚡ Performance Optimization

### For Speed
```ini
COMPUTE_TYPE=float16
DEFAULT_NUM_INFERENCE_STEPS=20
DEFAULT_IMAGE_HEIGHT=256
DEFAULT_IMAGE_WIDTH=256
```

### For Quality
```ini
COMPUTE_TYPE=float32
DEFAULT_NUM_INFERENCE_STEPS=75
DEFAULT_IMAGE_HEIGHT=768
DEFAULT_IMAGE_WIDTH=768
```

### For Lower Memory
```ini
COMPUTE_TYPE=float16
DEFAULT_NUM_INFERENCE_STEPS=20
```

## 🐛 Troubleshooting

### Out of Memory

```bash
# Use float16
COMPUTE_TYPE=float16 python main.py

# Or reduce image size and steps
python -c "
import requests
requests.post('http://localhost:8000/generate', json={
    'prompt': 'test',
    'height': 256,
    'width': 256,
    'num_inference_steps': 20
})
"
```

### Models Not Loading

```bash
# Clear cache and reinstall
pip cache purge
pip install -r requirements.txt --force-reinstall
```

### Slow Inference

```bash
# Verify GPU usage
nvidia-smi

# Check if models cached properly
# Look for model cache in ~/.cache/huggingface/
```

## 📦 Dependencies

Key packages:
- `fastapi` - REST API framework
- `torch` / `torchvision` - PyTorch
- `diffusers` - Stable Diffusion
- `transformers` - CLIP
- `pillow` - Image processing
- `pydantic` - Data validation
- `uvicorn` - ASGI server
- `pytest` - Testing

See [requirements.txt](requirements.txt) for complete list.

## 📄 License

This project is provided for educational purposes.

## 🤝 Contributing

Suggested improvements:
- Additional model integrations
- Performance optimizations
- Enhanced visualization
- Caching mechanisms
- Async request handling

## 📞 Support

For issues:
1. Check [docs/SETUP.md](docs/SETUP.md)
2. Review [docs/EXAMPLES.md](docs/EXAMPLES.md)
3. Check `/docs` endpoint
4. Review code comments

## 🎓 Credits

- **Stable Diffusion**: Stability AI
- **CLIP**: OpenAI
- **SAM2**: Meta
- **FastAPI**: Sebastián Ramírez
- **PyTorch**: Meta

## 📋 Checklist for Submission

- [x] Source code (src/)
- [x] REST API with required endpoints
- [x] Stable Diffusion integration
- [x] CLIP analysis
- [x] SAM2 segmentation
- [x] API documentation
- [x] Setup instructions (GPU & CPU)
- [x] Docker configuration
- [x] Test suite (unit + integration)
- [x] Error handling and validation
- [x] Example requests/responses
- [x] Architecture documentation
- [x] GitHub repository setup guide

## 🚀 Next Steps

1. **Read Setup Guide**: Start with [docs/SETUP.md](docs/SETUP.md)
2. **Install & Run**: `python main.py`
3. **Try Examples**: See [docs/EXAMPLES.md](docs/EXAMPLES.md)
4. **Run Tests**: `pytest -v`
5. **Explore API**: Visit http://localhost:8000/docs

---

**Ready to generate amazing images?** Let's get started! 🎨✨
