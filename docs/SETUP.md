# Installation and Setup Guide

## Quick Start

### Windows (Recommended: GPU Setup)

#### Prerequisites Check
```powershell
# Check Python version (need 3.9+)
python --version

# Check NVIDIA GPU (if available)
nvidia-smi
```

#### Setup Steps

1. **Navigate to project**
   ```powershell
   cd d:\college\Projects\image_generator
   ```

2. **Create virtual environment**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate
   ```

3. **Install dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```powershell
   # Copy example to .env
   Copy-Item .env.example -Destination .env
   
   # Edit .env with your settings
   notepad .env
   ```

5. **Run application**
   ```powershell
   python main.py
   ```

6. **Test the API**
   ```powershell
   # In another terminal
   curl http://localhost:8000/health
   
   # Or open in browser
   start http://localhost:8000/docs
   ```

### Linux/Mac Setup

#### Prerequisites
```bash
python3 --version  # Need 3.9+
pip3 --version
which nvidia-smi  # Check GPU (optional)
```

#### Setup Steps

```bash
# Navigate to project
cd ~/path/to/image_generator

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure
cp .env.example .env
nano .env  # or vim .env

# Run
python main.py

# Test (in another terminal)
curl http://localhost:8000/health
```

## GPU vs CPU Setup

### GPU Setup (Recommended for Production)

**Why use GPU:**
- 10-50x faster inference
- Better for real-time applications
- Enables batch processing

**Requirements:**
```
- NVIDIA GPU (RTX 3060 or better)
- CUDA 11.8+ installed
- cuDNN 8.0+
- 8-10 GB VRAM minimum
```

**Installation (Windows):**
```powershell
# PyTorch with CUDA support
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Install remaining dependencies
pip install -r requirements.txt

# Verify CUDA
python -c "import torch; print(torch.cuda.is_available())"
# Should print: True
```

**Installation (Linux):**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt

python -c "import torch; print(torch.cuda.is_available())"
```

**Configuration (.env):**
```ini
# GPU settings for optimal performance
DEVICE=cuda
COMPUTE_TYPE=float32  # Best quality
# or
COMPUTE_TYPE=float16  # Lower memory, slightly lower quality

# Default inference parameters
DEFAULT_NUM_INFERENCE_STEPS=50  # Lower = faster, higher = better quality
DEFAULT_GUIDANCE_SCALE=7.5

# Set image dimensions (smaller = faster)
DEFAULT_IMAGE_HEIGHT=512
DEFAULT_IMAGE_WIDTH=512
```

**Memory Usage by Resolution:**
- 256x256: 4-5 GB VRAM
- 512x512: 6-8 GB VRAM
- 768x768: 10-12 GB VRAM (may require float16)

### CPU Setup

**Why use CPU:**
- No special hardware required
- Works on any machine
- No VRAM limitations

**Requirements:**
```
- 16+ GB RAM
- 8+ GB swap space
- Multi-core CPU (8+ cores recommended)
```

**Installation:**
```bash
# Regular pip install works for CPU
pip install -r requirements.txt

# Verify
python -c "import torch; print(torch.cuda.is_available())"
# Should print: False (CPU mode)
```

**Configuration (.env):**
```ini
# CPU settings
DEVICE=cpu
COMPUTE_TYPE=float32  # Only supported precision

# Reduce inference steps for faster generation
DEFAULT_NUM_INFERENCE_STEPS=20  # Fast
DEFAULT_GUIDANCE_SCALE=7.5

# Use smaller image sizes for CPU
DEFAULT_IMAGE_HEIGHT=256
DEFAULT_IMAGE_WIDTH=256

# Increase timeout (CPU is slower)
REQUEST_TIMEOUT=600  # 10 minutes
```

**Typical CPU Performance:**
- 256x256, 20 steps: 5-10 minutes
- 512x512, 20 steps: 15-30 minutes
- 512x512, 50 steps: 40+ minutes

## Docker Setup

### Prerequisites
- Docker installed
- Docker Compose (for compose setup)
- NVIDIA Docker runtime (for GPU version)

### Quick Start with Docker

**CPU Version:**
```bash
# Build
docker build -t image-generator:cpu -f Dockerfile.cpu .

# Run
docker run -p 8000:8000 image-generator:cpu
```

**GPU Version:**
```bash
# Build
docker build -t image-generator:gpu -f Dockerfile.gpu .

# Run (requires nvidia-docker)
docker run --gpus all -p 8000:8000 image-generator:gpu
```

### Docker Compose

**Start with defaults (GPU):**
```bash
docker-compose up
```

**Start CPU version:**
```bash
docker-compose --profile cpu up
```

**Run in background:**
```bash
docker-compose up -d
docker-compose logs -f  # View logs
docker-compose down     # Stop
```

### Docker Environment Variables

```bash
# Run with custom settings
docker run \
  -p 8000:8000 \
  -e DEVICE=cpu \
  -e COMPUTE_TYPE=float32 \
  -e API_PORT=8000 \
  -e DEFAULT_NUM_INFERENCE_STEPS=20 \
  image-generator:cpu
```

## Verifying Installation

### Check Dependencies
```python
# Run this script to verify setup
python -c "
import sys
print(f'Python: {sys.version}')

import torch
print(f'PyTorch: {torch.__version__}')
print(f'CUDA Available: {torch.cuda.is_available()}')

from diffusers import StableDiffusionPipeline
print('Stable Diffusion: OK')

from transformers import CLIPModel
print('CLIP: OK')

import fastapi
print('FastAPI: OK')

print('\nAll dependencies installed successfully!')
"
```

### First Run Test
```bash
# Start server
python main.py

# In another terminal, test health endpoint
curl http://localhost:8000/health

# Expected response:
# {
#   \"status\": \"healthy\",
#   \"device\": \"cuda\" or \"cpu\",
#   \"models_loaded\": true
# }
```

## Troubleshooting Installation

### Issue: CUDA not found
```bash
# Verify CUDA installation
nvidia-smi

# If not installed, visit: https://developer.nvidia.com/cuda-downloads

# Force CPU mode as workaround
export DEVICE=cpu
python main.py
```

### Issue: Out of Memory during model load
```bash
# Solution 1: Use float16 precision
COMPUTE_TYPE=float16 python main.py

# Solution 2: Use CPU mode
DEVICE=cpu python main.py

# Solution 3: Close other applications
```

### Issue: Models downloading slowly
```bash
# Pre-download models manually
python -c "
from diffusers import StableDiffusionPipeline
pipeline = StableDiffusionPipeline.from_pretrained('runwayml/stable-diffusion-v1-5')

from transformers import CLIPModel
model = CLIPModel.from_pretrained('openai/clip-vit-base-patch32')
"
```

### Issue: Permission errors on Linux
```bash
# Run with proper permissions
sudo chown -R $USER:$USER ~/path/to/image_generator
cd ~/path/to/image_generator

# Or use Docker
docker build -t image-generator .
```

## Performance Tuning

### For Faster Generation
```ini
# Reduce inference steps
DEFAULT_NUM_INFERENCE_STEPS=20  # Fast (default 50)

# Reduce image size
DEFAULT_IMAGE_HEIGHT=256
DEFAULT_IMAGE_WIDTH=256

# Use float16 (GPU only)
COMPUTE_TYPE=float16
```

### For Better Quality
```ini
# Increase inference steps
DEFAULT_NUM_INFERENCE_STEPS=75

# Increase image size
DEFAULT_IMAGE_HEIGHT=768
DEFAULT_IMAGE_WIDTH=768

# Use float32
COMPUTE_TYPE=float32
```

### For Lower Memory Usage
```ini
# Use float16 precision (GPU only)
COMPUTE_TYPE=float16

# Reduce model sizes (if available)
STABLE_DIFFUSION_MODEL=runwayml/stable-diffusion-v1-5-inpaint
CLIP_MODEL=openai/clip-vit-base-patch32

# Reduce inference steps
DEFAULT_NUM_INFERENCE_STEPS=20
```

## Next Steps

1. **Start the API:**
   ```bash
   python main.py
   ```

2. **Open documentation:**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

3. **Try example request:**
   See [README.md](README.md) for API examples

4. **Run tests:**
   ```bash
   pytest -v
   ```
