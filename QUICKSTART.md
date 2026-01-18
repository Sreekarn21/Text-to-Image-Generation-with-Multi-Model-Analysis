# Quick Reference Guide

## Installation (5 minutes)

```bash
# 1. Navigate to project
cd d:\college\Projects\image_generator

# 2. Create environment
python -m venv venv
.\venv\Scripts\Activate  # Windows
# or
source venv/bin/activate  # Linux/Mac

# 3. Install
pip install -r requirements.txt

# 4. Run
python main.py
```

## API Usage (3 examples)

### 1. Generate Image
```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A beautiful sunset over mountains",
    "num_inference_steps": 50,
    "guidance_scale": 7.5
  }'
```

### 2. Analyze Image
```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{"image_base64": "...(base64 image)..."}'
```

### 3. Check Health
```bash
curl http://localhost:8000/health
```

## Configuration

Create/edit `.env`:
```ini
DEVICE=cuda           # or 'cpu'
COMPUTE_TYPE=float32  # or 'float16'
API_PORT=8000
```

## Testing

```bash
pytest -v              # All tests
pytest --cov=src      # With coverage
```

## Docker

```bash
# Build
docker build -t image-gen:cpu -f Dockerfile.cpu .

# Run
docker run -p 8000:8000 image-gen:cpu
```

## Documentation Links

| Link | Purpose |
|------|---------|
| [README.md](README.md) | Overview & features |
| [docs/SETUP.md](docs/SETUP.md) | Installation guide |
| [docs/EXAMPLES.md](docs/EXAMPLES.md) | API examples |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | System design |

## Endpoints Summary

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check |
| `/generate` | POST | Generate + analyze image |
| `/analyze` | POST | Analyze image |
| `/segment` | POST | Segmentation |
| `/probe` | POST | Concept check |
| `/visualize` | POST | Visualization |

## Common Issues

| Issue | Solution |
|-------|----------|
| CUDA not found | Add `DEVICE=cpu` to .env |
| Out of memory | Set `COMPUTE_TYPE=float16` |
| Slow generation | Reduce `num_inference_steps` |
| Models downloading | Be patient, first run downloads ~4GB |

## Performance Tips

**Fast** (25-35 seconds):
```json
{"num_inference_steps": 20, "height": 256, "width": 256}
```

**Balanced** (50-70 seconds):
```json
{"num_inference_steps": 50, "height": 512, "width": 512}
```

**Quality** (2+ minutes):
```json
{"num_inference_steps": 100, "height": 768, "width": 768}
```

## Hardware Requirements

| Component | GPU | CPU |
|-----------|-----|-----|
| RAM | 16 GB | 16+ GB |
| VRAM | 8+ GB | N/A |
| Speed | 1 min | 5-10 min |

## Project Structure Overview

```
image_generator/
├── src/models/     # Model implementations
├── src/api/        # API endpoints
├── config/         # Configuration
├── tests/          # Test suite
├── docs/           # Documentation
├── main.py         # FastAPI app
└── requirements.txt
```

## First Run Checklist

- [ ] Python 3.9+ installed
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] .env configured
- [ ] Server started
- [ ] Can access http://localhost:8000/docs
- [ ] Health check passes

## Useful Commands

```bash
# View all endpoints
curl http://localhost:8000/docs

# Check GPU
nvidia-smi

# Monitor logs
tail -f logs/app.log

# Clean cache
pip cache purge

# Run specific test
pytest tests/test_api.py::TestGenerateEndpoint::test_generate_valid_request -v
```

## Model Information

| Model | Size | Purpose |
|-------|------|---------|
| Stable Diffusion v1.5 | 4GB | Text → Image |
| CLIP ViT-B/32 | 350MB | Image analysis |
| SAM2 Hiera Large | 2.5GB | Segmentation |

Total: ~7 GB download, ~8-10 GB VRAM needed

## Response Format

### Generate Response
```json
{
  "request_id": "uuid",
  "generated_image": "base64...",
  "clip_analysis": {
    "concepts": ["..."],
    "confidence_scores": {...}
  },
  "basic_segmentation": {
    "num_regions": 3,
    "polygons": [...]
  }
}
```

## Support Resources

- **API Docs**: http://localhost:8000/docs (interactive)
- **Setup Guide**: [docs/SETUP.md](docs/SETUP.md)
- **Examples**: [docs/EXAMPLES.md](docs/EXAMPLES.md)
- **Architecture**: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## Next Steps

1. Install following [SETUP.md](docs/SETUP.md)
2. Run `python main.py`
3. Try examples from [EXAMPLES.md](docs/EXAMPLES.md)
4. Run tests with `pytest`
5. Deploy with Docker if needed

---

**Ready? Start with:** `python main.py` then visit http://localhost:8000/docs
