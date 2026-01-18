# API Examples and Testing Guide

## Prerequisites

1. API running at `http://localhost:8000`
2. curl, Python requests, or Postman installed

## Python Testing Setup

```python
import requests
import base64
from pathlib import Path

BASE_URL = "http://localhost:8000"

def image_to_base64(image_path):
    """Convert image file to base64."""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode()

def save_base64_image(b64_str, output_path):
    """Save base64 image to file."""
    image_data = base64.b64decode(b64_str)
    with open(output_path, "wb") as f:
        f.write(image_data)
```

## Example 1: Health Check

### Using curl
```bash
curl -X GET "http://localhost:8000/health"
```

### Using Python
```python
response = requests.get(f"{BASE_URL}/health")
print(response.json())
```

**Expected Output:**
```json
{
  "status": "healthy",
  "device": "cuda",
  "models_loaded": true
}
```

---

## Example 2: Generate Simple Image

### Using curl
```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A cat sitting on a sunny windowsill",
    "num_inference_steps": 50,
    "guidance_scale": 7.5,
    "height": 512,
    "width": 512
  }' | python -m json.tool
```

### Using Python
```python
import json

payload = {
    "prompt": "A cat sitting on a sunny windowsill",
    "num_inference_steps": 50,
    "guidance_scale": 7.5,
    "height": 512,
    "width": 512
}

response = requests.post(f"{BASE_URL}/generate", json=payload)
data = response.json()

# Save generated image
save_base64_image(data["generated_image"], "generated_cat.png")

# Print analysis
print("CLIP Analysis:")
print(json.dumps(data["clip_analysis"], indent=2))

print("\nSegmentation:")
print(f"Regions found: {data['basic_segmentation']['num_regions']}")
```

**Expected Response Fields:**
- `request_id`: Unique identifier
- `generated_image`: Base64 encoded image
- `clip_analysis`: Concepts and confidence scores
- `basic_segmentation`: Segmentation masks and polygons

---

## Example 3: Generate with Custom Parameters

### Fast Generation (Low Steps)
```python
# For quick generation
fast_payload = {
    "prompt": "A mountain landscape at sunset",
    "num_inference_steps": 20,  # Fast
    "guidance_scale": 7.5,
    "height": 256,  # Smaller size
    "width": 256
}

response = requests.post(f"{BASE_URL}/generate", json=fast_payload)
```

### High Quality (Many Steps)
```python
# For high-quality generation
quality_payload = {
    "prompt": "A mountain landscape at sunset with detailed clouds",
    "num_inference_steps": 75,  # High quality
    "guidance_scale": 8.5,
    "height": 768,  # Larger size
    "width": 768
}

response = requests.post(f"{BASE_URL}/generate", json=quality_payload)
```

### Reproducible Generation (With Seed)
```python
# Same seed = same image
reproducible_payload = {
    "prompt": "A dog playing in the park",
    "num_inference_steps": 50,
    "guidance_scale": 7.5,
    "height": 512,
    "width": 512,
    "seed": 42  # Fixed seed for reproducibility
}

response = requests.post(f"{BASE_URL}/generate", json=reproducible_payload)
```

---

## Example 4: Analyze Existing Image

### From File
```python
# Load image
image_path = "path/to/your/image.jpg"
image_base64 = image_to_base64(image_path)

# Analyze
payload = {"image_base64": image_base64}
response = requests.post(f"{BASE_URL}/analyze", json=payload)

data = response.json()

print("Request ID:", data["request_id"])
print("\nDetected Concepts:")
for concept, score in data["clip_analysis"]["confidence_scores"].items():
    print(f"  {concept}: {score:.2%}")

print(f"\nSegmentation: {data['segmentation']['num_regions']} regions found")
```

### From URL
```python
# Download and analyze
import urllib.request

image_url = "https://example.com/image.jpg"
local_path = "temp_image.jpg"
urllib.request.urlretrieve(image_url, local_path)

image_base64 = image_to_base64(local_path)
response = requests.post(f"{BASE_URL}/analyze", 
                        json={"image_base64": image_base64})
```

---

## Example 5: Probe for Specific Concepts

### Check for Multiple Concepts
```python
image_base64 = image_to_base64("image.jpg")

concepts_to_check = [
    "dog", "cat", "bird",
    "outdoor", "indoor",
    "sunny", "rainy",
    "happy", "sad"
]

payload = {
    "image_base64": image_base64,
    "concepts": concepts_to_check
}

response = requests.post(f"{BASE_URL}/probe", json=payload)
data = response.json()

print("Concept Probe Results:")
for concept, score in data["global_analysis"]["confidence_scores"].items():
    confidence = "✓" if score > 0.5 else "✗"
    print(f"  {confidence} {concept}: {score:.1%}")
```

### Find Top Concepts
```python
response = requests.post(f"{BASE_URL}/probe", json=payload)
data = response.json()

# Sort by confidence
scores = data["global_analysis"]["confidence_scores"]
top_concepts = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:5]

print("Top 5 Concepts:")
for concept, score in top_concepts:
    print(f"  {concept}: {score:.1%}")
```

---

## Example 6: Advanced Segmentation

### Segment with Point Prompts
```python
image_base64 = image_to_base64("image.jpg")

# Click points in the image (example coordinates)
points = [
    [256, 256],  # Center
    [128, 128],  # Top-left region
    [384, 384]   # Bottom-right region
]

payload = {
    "image_base64": image_base64,
    "points": points
}

response = requests.post(f"{BASE_URL}/segment", json=payload)
data = response.json()

print(f"Segments found: {data['segmentation']['num_regions']}")
```

### Segment with Bounding Boxes
```python
# Define regions with bounding boxes
boxes = [
    [100, 100, 300, 300],  # x1, y1, x2, y2
    [300, 300, 500, 500],
]

payload = {
    "image_base64": image_base64,
    "boxes": boxes
}

response = requests.post(f"{BASE_URL}/segment", json=payload)
```

---

## Example 7: Batch Processing

### Generate Multiple Images
```python
prompts = [
    "A red car in the city",
    "A blue bicycle in the park",
    "A green tree in the forest",
]

results = []

for i, prompt in enumerate(prompts):
    print(f"Generating {i+1}/{len(prompts)}: {prompt}")
    
    payload = {
        "prompt": prompt,
        "num_inference_steps": 30  # Fast
    }
    
    response = requests.post(f"{BASE_URL}/generate", json=payload)
    data = response.json()
    
    # Save image
    filename = f"generated_{i:02d}.png"
    save_base64_image(data["generated_image"], filename)
    
    results.append({
        "prompt": prompt,
        "filename": filename,
        "concepts": data["clip_analysis"]["concepts"][:3]
    })

# Print summary
for result in results:
    print(f"\n{result['filename']}: {result['concepts']}")
```

---

## Example 8: Error Handling

### Handle API Errors
```python
import json

def make_api_call(endpoint, payload):
    """Make API call with error handling."""
    try:
        response = requests.post(
            f"{BASE_URL}/{endpoint}",
            json=payload,
            timeout=300  # 5 minute timeout
        )
        
        # Check for HTTP errors
        if response.status_code != 200:
            error_data = response.json()
            print(f"Error {response.status_code}:")
            print(f"  {error_data.get('detail', 'Unknown error')}")
            return None
        
        return response.json()
        
    except requests.Timeout:
        print("Request timeout - generation took too long")
        return None
    except requests.ConnectionError:
        print("Connection error - API not running?")
        return None
    except json.JSONDecodeError:
        print("Invalid response format")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None

# Usage
payload = {"prompt": "Test image"}
data = make_api_call("generate", payload)
if data:
    print("Success!")
```

---

## Example 9: Complete Pipeline

### Full Analysis Workflow
```python
import json
from datetime import datetime

def full_pipeline(prompt):
    """Complete workflow: generate, analyze, segment."""
    
    print(f"Starting pipeline for: {prompt}")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 1. Generate image
    print("Step 1: Generating image...")
    generate_payload = {
        "prompt": prompt,
        "num_inference_steps": 50,
        "guidance_scale": 7.5
    }
    
    gen_response = requests.post(
        f"{BASE_URL}/generate",
        json=generate_payload
    )
    gen_data = gen_response.json()
    request_id = gen_data["request_id"]
    
    # Save generated image
    gen_image_path = f"outputs/{timestamp}_generated.png"
    save_base64_image(gen_data["generated_image"], gen_image_path)
    print(f"  ✓ Generated image saved: {gen_image_path}")
    
    # 2. Analyze with CLIP
    print("Step 2: Analyzing with CLIP...")
    concepts = gen_data["clip_analysis"]["concepts"]
    scores = gen_data["clip_analysis"]["confidence_scores"]
    print(f"  ✓ Top concepts: {', '.join(concepts[:5])}")
    
    # 3. Probe for additional concepts
    print("Step 3: Probing for specific concepts...")
    probe_concepts = ["person", "animal", "outdoor", "indoor", "vehicle"]
    probe_payload = {
        "image_base64": gen_data["generated_image"],
        "concepts": probe_concepts
    }
    
    probe_response = requests.post(
        f"{BASE_URL}/probe",
        json=probe_payload
    )
    probe_data = probe_response.json()
    print(f"  ✓ Probe results: {probe_data['global_analysis']['confidence_scores']}")
    
    # 4. Segmentation
    print("Step 4: Segmenting image...")
    num_regions = gen_data["basic_segmentation"]["num_regions"]
    print(f"  ✓ Found {num_regions} regions")
    
    # Save results
    results = {
        "timestamp": timestamp,
        "prompt": prompt,
        "request_id": request_id,
        "generated_image": gen_image_path,
        "clip_analysis": gen_data["clip_analysis"],
        "segmentation": {
            "num_regions": num_regions,
            "num_polygons": len(gen_data["basic_segmentation"]["polygons"])
        }
    }
    
    results_path = f"outputs/{timestamp}_results.json"
    with open(results_path, "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"\n✓ Pipeline complete!")
    print(f"  Results saved to: {results_path}")
    
    return results

# Run pipeline
results = full_pipeline("A majestic eagle flying over snowy mountains")
```

---

## Testing Checklist

- [ ] Health check passes
- [ ] Image generation works
- [ ] Generated images are valid
- [ ] CLIP analysis returns concepts
- [ ] Confidence scores are in valid range (0-1)
- [ ] Segmentation finds regions
- [ ] Error handling works for invalid inputs
- [ ] API documentation loads at `/docs`

## Performance Benchmarks

Typical response times (GPU - RTX 3060):

| Operation | Speed |
|-----------|-------|
| Health check | <100ms |
| Image generation (20 steps) | 20-30s |
| Image generation (50 steps) | 50-70s |
| CLIP analysis | 2-3s |
| Segmentation | 5-10s |
| Total (/generate endpoint) | 60-85s |

CPU performance is typically 5-10x slower.

## Troubleshooting API Calls

### API returns 500 error
```python
# Check health
response = requests.get(f"{BASE_URL}/health")
print(response.status_code)  # Should be 200

# Check server logs for details
# Reduce request complexity
payload = {
    "prompt": "cat",  # Short prompt
    "num_inference_steps": 20,  # Few steps
    "height": 256,
    "width": 256
}
```

### Request times out
```python
# Increase timeout
response = requests.post(
    f"{BASE_URL}/generate",
    json=payload,
    timeout=600  # 10 minutes
)

# Or reduce complexity
payload["num_inference_steps"] = 20
payload["height"] = 256
```

### Invalid base64 image
```python
# Verify image conversion
with open("image.jpg", "rb") as f:
    img_b64 = base64.b64encode(f.read()).decode()
    print(f"Length: {len(img_b64)}")  # Should be > 1000
    
# Test decode
decoded = base64.b64decode(img_b64)
print(f"Decoded size: {len(decoded)} bytes")
```
