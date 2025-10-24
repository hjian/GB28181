"""Example: Running inference using the ML Platform."""

import requests
import numpy as np
import json
import time
from pathlib import Path

# API endpoint
API_BASE_URL = "http://localhost:8000/api/v1"


def predict_with_array():
    """Run prediction with numpy array data."""
    
    print("\n" + "="*60)
    print("Example 1: Prediction with Array Data")
    print("="*60 + "\n")
    
    # Generate random input data (e.g., for a simple classifier)
    input_data = np.random.randn(1, 10).tolist()
    
    request_data = {
        "model_name": "my_model",
        "model_version": "latest",
        "input_data": input_data
    }
    
    print("Sending prediction request...")
    start_time = time.time()
    
    response = requests.post(
        f"{API_BASE_URL}/inference/predict",
        json=request_data
    )
    
    elapsed_time = (time.time() - start_time) * 1000
    
    if response.status_code == 200:
        result = response.json()
        print(f"✓ Prediction successful")
        print(f"Request ID: {result['request_id']}")
        print(f"Server Latency: {result['latency_ms']:.2f}ms")
        print(f"Total Latency: {elapsed_time:.2f}ms")
        print(f"Predictions: {json.dumps(result['predictions'][:5], indent=2)}...")  # Show first 5
        return result
    else:
        print(f"✗ Prediction failed: {response.text}")
        return None


def predict_with_image():
    """Run prediction with image file."""
    
    print("\n" + "="*60)
    print("Example 2: Prediction with Image")
    print("="*60 + "\n")
    
    # Create a dummy image (in practice, use a real image)
    from PIL import Image
    import io
    
    # Create a random RGB image
    img_array = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
    img = Image.fromarray(img_array)
    
    # Convert to bytes
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    
    print("Sending image for prediction...")
    start_time = time.time()
    
    response = requests.post(
        f"{API_BASE_URL}/inference/predict/image",
        files={'file': ('test_image.jpg', img_bytes, 'image/jpeg')},
        data={
            'model_name': 'resnet50',
            'model_version': 'latest'
        }
    )
    
    elapsed_time = (time.time() - start_time) * 1000
    
    if response.status_code == 200:
        result = response.json()
        print(f"✓ Image prediction successful")
        print(f"Request ID: {result['request_id']}")
        print(f"Server Latency: {result['latency_ms']:.2f}ms")
        print(f"Total Latency: {elapsed_time:.2f}ms")
        print(f"Filename: {result['filename']}")
        print(f"Top predictions: {json.dumps(result['predictions'][:5], indent=2)}...")
        return result
    else:
        print(f"✗ Image prediction failed: {response.text}")
        return None


def batch_predict():
    """Run batch prediction."""
    
    print("\n" + "="*60)
    print("Example 3: Batch Prediction")
    print("="*60 + "\n")
    
    # Generate multiple input samples
    batch_size = 10
    input_data = np.random.randn(batch_size, 10).tolist()
    
    request_data = {
        "model_name": "my_model",
        "model_version": "latest",
        "input_data": input_data
    }
    
    print(f"Sending batch prediction request (batch_size={batch_size})...")
    start_time = time.time()
    
    response = requests.post(
        f"{API_BASE_URL}/inference/predict",
        json=request_data
    )
    
    elapsed_time = (time.time() - start_time) * 1000
    
    if response.status_code == 200:
        result = response.json()
        print(f"✓ Batch prediction successful")
        print(f"Request ID: {result['request_id']}")
        print(f"Total Latency: {result['latency_ms']:.2f}ms")
        print(f"Avg Latency per sample: {result['latency_ms'] / batch_size:.2f}ms")
        print(f"Throughput: {batch_size / (result['latency_ms'] / 1000):.2f} samples/sec")
        return result
    else:
        print(f"✗ Batch prediction failed: {response.text}")
        return None


def get_inference_stats():
    """Get inference statistics."""
    
    print("\n" + "="*60)
    print("Inference Statistics")
    print("="*60 + "\n")
    
    response = requests.get(f"{API_BASE_URL}/inference/stats")
    
    if response.status_code == 200:
        stats = response.json()
        print("Overall Statistics:")
        print(f"  Total Requests: {stats.get('total_requests', 0)}")
        print(f"  Successful: {stats.get('successful_requests', 0)}")
        print(f"  Failed: {stats.get('failed_requests', 0)}")
        print(f"  Avg Latency: {stats.get('avg_latency_ms', 0):.2f}ms")
        print(f"  P95 Latency: {stats.get('p95_latency_ms', 0):.2f}ms")
        print(f"  Min Latency: {stats.get('min_latency_ms', 0):.2f}ms")
        print(f"  Max Latency: {stats.get('max_latency_ms', 0):.2f}ms")
        return stats
    else:
        print(f"✗ Failed to get stats: {response.text}")
        return None


def stress_test(num_requests=100):
    """Run a simple stress test."""
    
    print("\n" + "="*60)
    print(f"Stress Test ({num_requests} requests)")
    print("="*60 + "\n")
    
    latencies = []
    successes = 0
    failures = 0
    
    for i in range(num_requests):
        input_data = np.random.randn(1, 10).tolist()
        request_data = {
            "model_name": "my_model",
            "model_version": "latest",
            "input_data": input_data
        }
        
        start_time = time.time()
        response = requests.post(f"{API_BASE_URL}/inference/predict", json=request_data)
        latency = (time.time() - start_time) * 1000
        
        if response.status_code == 200:
            successes += 1
            latencies.append(latency)
        else:
            failures += 1
        
        if (i + 1) % 10 == 0:
            print(f"Progress: {i + 1}/{num_requests} requests completed")
    
    print("\n" + "="*60)
    print("Stress Test Results")
    print("="*60)
    print(f"Total Requests: {num_requests}")
    print(f"Successful: {successes}")
    print(f"Failed: {failures}")
    
    if latencies:
        print(f"Avg Latency: {np.mean(latencies):.2f}ms")
        print(f"Min Latency: {np.min(latencies):.2f}ms")
        print(f"Max Latency: {np.max(latencies):.2f}ms")
        print(f"P50 Latency: {np.percentile(latencies, 50):.2f}ms")
        print(f"P95 Latency: {np.percentile(latencies, 95):.2f}ms")
        print(f"P99 Latency: {np.percentile(latencies, 99):.2f}ms")
        print(f"Throughput: {successes / (sum(latencies) / 1000):.2f} req/sec")


def main():
    """Run all inference examples."""
    
    print("""
╔══════════════════════════════════════════════════════════════╗
║          ML Platform - Inference Examples                   ║
║          训推一体化平台 - 推理示例                             ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Run examples
    predict_with_array()
    predict_with_image()
    batch_predict()
    get_inference_stats()
    
    # Optional: Run stress test
    run_stress_test = input("\nRun stress test? (y/n): ").lower().strip() == 'y'
    if run_stress_test:
        num_requests = int(input("Number of requests (default 100): ") or "100")
        stress_test(num_requests)


if __name__ == "__main__":
    main()
