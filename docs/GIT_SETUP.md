# Git Repository Structure

This project is designed to be deployed to a GitHub repository.

## Repository Structure

```
image_generator/
├── .github/
│   └── workflows/              # CI/CD pipelines (optional)
│       └── tests.yml
├── src/
│   ├── models/
│   │   ├── __init__.py
│   │   ├── stable_diffusion.py
│   │   ├── clip_analyzer.py
│   │   └── sam2_segmenter.py
│   └── api/
│       ├── __init__.py
│       ├── schemas.py
│       └── utils.py
├── config/
│   ├── __init__.py
│   └── settings.py
├── tests/
│   ├── __init__.py
│   ├── test_models.py
│   ├── test_api.py
│   ├── test_utils.py
│   └── test_data/           # (Optional) Test fixtures
├── docs/
│   ├── README.md            # Main documentation
│   ├── SETUP.md             # Setup instructions
│   ├── EXAMPLES.md          # API examples
│   └── ARCHITECTURE.md      # This file
├── outputs/                 # Generated images (ignored)
├── .env.example             # Environment template
├── .gitignore              # Git ignore rules
├── requirements.txt        # Python dependencies
├── main.py                # FastAPI application
├── Dockerfile.cpu         # CPU Docker image
├── Dockerfile.gpu         # GPU Docker image
├── docker-compose.yml     # Docker Compose config
├── pytest.ini            # Pytest configuration
└── README.md             # Repository root README
```

## GitHub Setup

### 1. Create Repository

```bash
cd d:\college\Projects\image_generator
git init
git remote add origin https://github.com/YOUR_USERNAME/image_generator.git
```

### 2. Create .gitignore

The `.gitignore` file is already included in this project.

### 3. Initial Commit

```bash
git add .
git commit -m "Initial commit: Text-to-Image generation pipeline with multi-model analysis"
git branch -M main
git push -u origin main
```

### 4. Repository Settings

On GitHub:

1. **Make repository private** (Settings → Visibility)
2. **Add collaborators** if needed
3. **Enable branch protection** (Settings → Branches)
   - Require PR reviews
   - Require status checks to pass
4. **Configure CI/CD** (if using GitHub Actions)

## CI/CD Pipeline Example

Create `.github/workflows/tests.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.10
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      run: pytest tests/ --cov=src --cov=main
```

## Repository Management

### Branching Strategy

```
main (production)
├── develop
│   ├── feature/sam2-improvements
│   ├── feature/api-caching
│   └── bugfix/memory-leak
```

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `test`: Tests
- `chore`: Build, dependencies
- `perf`: Performance improvement

**Example**:
```
feat(models): Add SAM2 segmentation with fallback

- Implement SAM2 segmenter with OpenCV fallback
- Add polygon extraction from masks
- Handle GPU/CPU mode selection

Fixes #123
```

### Release Tags

```bash
# Create release
git tag -a v1.0.0 -m "Version 1.0.0: Initial release"
git push origin v1.0.0

# Create GitHub Release from tag
# Include:
# - Changelog
# - Known issues
# - Installation instructions
# - Setup guide for GPU/CPU
```

## Repository Contents Checklist

- [x] Source code (`src/`)
- [x] Tests (`tests/`)
- [x] Documentation (`docs/`)
- [x] Configuration files
- [x] Docker files
- [x] Requirements.txt
- [x] .gitignore
- [x] .env.example
- [x] README.md
- [ ] CHANGELOG.md (to be created for releases)
- [ ] LICENSE file (to be created)

## Important Files for Submission

Required for submission:

1. **Source Code**
   - `src/models/*.py` - Model implementations
   - `src/api/*.py` - API layer
   - `main.py` - FastAPI application
   - `config/` - Configuration

2. **Tests**
   - `tests/test_*.py` - Test suite
   - `pytest.ini` - Test configuration
   - Coverage reports

3. **Documentation**
   - `docs/README.md` - Main documentation
   - `docs/SETUP.md` - Setup instructions
   - `docs/EXAMPLES.md` - API examples
   - `docs/ARCHITECTURE.md` - Architecture

4. **Configuration**
   - `requirements.txt` - Dependencies
   - `.env.example` - Environment template
   - `Dockerfile.cpu` / `Dockerfile.gpu` - Docker configs
   - `docker-compose.yml` - Compose configuration

5. **Output Examples**
   - Sample generated images
   - Sample API responses
   - Test results

## Private GitHub Repository Guide

### Making Repository Private

1. Go to repository Settings
2. Scroll to "Danger Zone"
3. Click "Change repository visibility"
4. Select "Private"
5. Confirm

### Adding Collaborators

1. Settings → Collaborators and teams
2. Click "Add people"
3. Search for collaborators by username
4. Select permission level (Pull, Triage, Push, Admin)

### Branch Protection

1. Settings → Branches
2. Add rule
3. Pattern: `main`
4. Require:
   - Pull request reviews
   - Status checks (if using CI/CD)
   - Up to date with base branch

### README for Graders

Include in root `README.md`:

```markdown
# Text-to-Image Generation Pipeline

## Quick Start

1. Clone the repository
2. Follow [docs/SETUP.md](docs/SETUP.md) for installation
3. Run `python main.py`
4. Visit http://localhost:8000/docs

## Project Structure

- `src/` - Source code
- `docs/` - Documentation
- `tests/` - Test suite

## Key Features

- Text-to-image generation (Stable Diffusion)
- Image analysis (CLIP)
- Instance segmentation (SAM2)
- RESTful API with comprehensive endpoints
- GPU and CPU support

## Documentation

- [Main Documentation](docs/README.md)
- [Setup Guide](docs/SETUP.md)
- [API Examples](docs/EXAMPLES.md)
- [Architecture](docs/ARCHITECTURE.md)

## Evaluation

See the [Evaluation Criteria](#evaluation-criteria) section in [docs/README.md](docs/README.md)
```

## Version Control Best Practices

### Regular Commits
```bash
git add src/
git commit -m "feat: Improve error handling in CLIP analyzer"
git push origin develop
```

### Pull Requests
1. Create feature branch
2. Make changes
3. Push to GitHub
4. Create Pull Request
5. Request review
6. Merge after approval

### Keeping Repository Clean

```bash
# Delete merged branches
git branch -d feature/branch-name

# Remove from remote
git push origin --delete feature/branch-name

# Clean up local branches
git branch -r | grep ':.*/:' | cut -d'/' -f2- | xargs git branch -rD
```
