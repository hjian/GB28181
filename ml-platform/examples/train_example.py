"""Example: Training a model using the ML Platform."""

import requests
import time
import json

# API endpoint
API_BASE_URL = "http://localhost:8000/api/v1"


def create_training_job():
    """Create a new training job."""
    
    job_config = {
        "model_type": "resnet50",
        "dataset": "imagenet",
        "hyperparameters": {
            "batch_size": 32,
            "learning_rate": 0.001,
            "epochs": 10,
            "optimizer": "adam",
            "scheduler": "cosine"
        }
    }
    
    print("Creating training job...")
    response = requests.post(
        f"{API_BASE_URL}/training/jobs",
        json=job_config
    )
    
    if response.status_code == 200:
        result = response.json()
        job_id = result["job_id"]
        print(f"✓ Training job created: {job_id}")
        return job_id
    else:
        print(f"✗ Failed to create job: {response.text}")
        return None


def check_job_status(job_id):
    """Check training job status."""
    
    print(f"\nChecking job status: {job_id}")
    response = requests.get(f"{API_BASE_URL}/training/jobs/{job_id}")
    
    if response.status_code == 200:
        status = response.json()
        print(f"Status: {status['status']}")
        
        if status.get('metrics'):
            print(f"Metrics: {json.dumps(status['metrics'], indent=2)}")
        
        return status
    else:
        print(f"✗ Failed to get status: {response.text}")
        return None


def monitor_training(job_id, check_interval=10):
    """Monitor training job until completion."""
    
    print(f"\n{'='*60}")
    print("Monitoring training job...")
    print(f"{'='*60}\n")
    
    while True:
        status = check_job_status(job_id)
        
        if status and status['status'] in ['completed', 'failed', 'cancelled']:
            print(f"\n{'='*60}")
            print(f"Training {status['status'].upper()}")
            print(f"{'='*60}\n")
            
            if status['status'] == 'completed':
                print("Final metrics:")
                print(json.dumps(status['metrics'], indent=2))
            elif status['status'] == 'failed':
                print(f"Error: {status.get('error_message', 'Unknown error')}")
            
            break
        
        print(f"Waiting {check_interval}s before next check...")
        time.sleep(check_interval)


def main():
    """Run training example."""
    
    print("""
╔══════════════════════════════════════════════════════════════╗
║          ML Platform - Training Example                     ║
║          训推一体化平台 - 训练示例                             ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Create training job
    job_id = create_training_job()
    
    if job_id:
        # Monitor training progress
        monitor_training(job_id, check_interval=10)


if __name__ == "__main__":
    main()
