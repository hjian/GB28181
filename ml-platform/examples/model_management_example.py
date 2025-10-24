"""Example: Model management using the ML Platform."""

import requests
import json

# API endpoint
API_BASE_URL = "http://localhost:8000/api/v1"


def list_all_models():
    """List all registered models."""
    
    print("\n" + "="*60)
    print("Listing All Models")
    print("="*60 + "\n")
    
    response = requests.get(f"{API_BASE_URL}/models")
    
    if response.status_code == 200:
        result = response.json()
        models = result.get('models', [])
        
        if models:
            print(f"Found {len(models)} models:")
            for i, model in enumerate(models, 1):
                print(f"  {i}. {model}")
        else:
            print("No models found")
        
        return models
    else:
        print(f"✗ Failed to list models: {response.text}")
        return []


def list_model_versions(model_name):
    """List versions of a specific model."""
    
    print("\n" + "="*60)
    print(f"Listing Versions: {model_name}")
    print("="*60 + "\n")
    
    response = requests.get(f"{API_BASE_URL}/models/{model_name}/versions")
    
    if response.status_code == 200:
        result = response.json()
        versions = result.get('versions', [])
        
        if versions:
            print(f"Found {len(versions)} versions:")
            for i, version in enumerate(versions, 1):
                print(f"\n  Version {i}: {version['version']}")
                print(f"    Type: {version['model_type']}")
                print(f"    Framework: {version['framework']}")
                print(f"    Created: {version['created_at']}")
                
                if version.get('metrics'):
                    print(f"    Metrics:")
                    for key, value in version['metrics'].items():
                        print(f"      - {key}: {value}")
        else:
            print("No versions found")
        
        return versions
    else:
        print(f"✗ Failed to list versions: {response.text}")
        return []


def get_model_version_details(model_name, version):
    """Get detailed information about a model version."""
    
    print("\n" + "="*60)
    print(f"Model Version Details: {model_name}:{version}")
    print("="*60 + "\n")
    
    response = requests.get(f"{API_BASE_URL}/models/{model_name}/versions/{version}")
    
    if response.status_code == 200:
        details = response.json()
        print(f"Model Name: {details['model_name']}")
        print(f"Version: {details['version']}")
        print(f"Type: {details['model_type']}")
        print(f"Framework: {details['framework']}")
        print(f"Created: {details['created_at']}")
        
        if details.get('metrics'):
            print("\nMetrics:")
            print(json.dumps(details['metrics'], indent=2))
        
        if details.get('metadata'):
            print("\nMetadata:")
            print(json.dumps(details['metadata'], indent=2))
        
        return details
    else:
        print(f"✗ Failed to get version details: {response.text}")
        return None


def promote_model_to_production(model_name, version):
    """Promote a model version to production."""
    
    print("\n" + "="*60)
    print(f"Promoting to Production: {model_name}:{version}")
    print("="*60 + "\n")
    
    response = requests.post(
        f"{API_BASE_URL}/models/{model_name}/versions/{version}/promote"
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✓ {result['message']}")
        return True
    else:
        print(f"✗ Failed to promote model: {response.text}")
        return False


def delete_model_version(model_name, version):
    """Delete a model version."""
    
    print("\n" + "="*60)
    print(f"Deleting Model Version: {model_name}:{version}")
    print("="*60 + "\n")
    
    confirm = input(f"Are you sure you want to delete {model_name}:{version}? (yes/no): ")
    
    if confirm.lower() != 'yes':
        print("Deletion cancelled")
        return False
    
    response = requests.delete(
        f"{API_BASE_URL}/models/{model_name}/versions/{version}"
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✓ {result['message']}")
        return True
    else:
        print(f"✗ Failed to delete model: {response.text}")
        return False


def compare_model_versions(model_name, version1, version2):
    """Compare two model versions."""
    
    print("\n" + "="*60)
    print(f"Comparing Versions: {model_name}")
    print(f"{version1} vs {version2}")
    print("="*60 + "\n")
    
    # Get details for both versions
    response1 = requests.get(f"{API_BASE_URL}/models/{model_name}/versions/{version1}")
    response2 = requests.get(f"{API_BASE_URL}/models/{model_name}/versions/{version2}")
    
    if response1.status_code == 200 and response2.status_code == 200:
        details1 = response1.json()
        details2 = response2.json()
        
        print(f"{'Attribute':<20} {'Version ' + version1:<25} {'Version ' + version2:<25}")
        print("-" * 70)
        
        # Compare basic info
        print(f"{'Type':<20} {details1.get('model_type', 'N/A'):<25} {details2.get('model_type', 'N/A'):<25}")
        print(f"{'Framework':<20} {details1.get('framework', 'N/A'):<25} {details2.get('framework', 'N/A'):<25}")
        print(f"{'Created':<20} {details1.get('created_at', 'N/A'):<25} {details2.get('created_at', 'N/A'):<25}")
        
        # Compare metrics
        metrics1 = details1.get('metrics', {})
        metrics2 = details2.get('metrics', {})
        
        if metrics1 or metrics2:
            print("\nMetrics Comparison:")
            all_metrics = set(metrics1.keys()) | set(metrics2.keys())
            
            for metric in sorted(all_metrics):
                val1 = metrics1.get(metric, 'N/A')
                val2 = metrics2.get(metric, 'N/A')
                
                if isinstance(val1, float) and isinstance(val2, float):
                    diff = val2 - val1
                    print(f"{'  ' + metric:<20} {val1:<25.4f} {val2:<25.4f} (Δ {diff:+.4f})")
                else:
                    print(f"{'  ' + metric:<20} {str(val1):<25} {str(val2):<25}")
        
        return True
    else:
        print("✗ Failed to compare versions")
        return False


def main():
    """Run model management examples."""
    
    print("""
╔══════════════════════════════════════════════════════════════╗
║          ML Platform - Model Management Examples            ║
║          训推一体化平台 - 模型管理示例                         ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    # List all models
    models = list_all_models()
    
    # If models exist, show version management
    if models:
        # Show versions for first model
        model_name = models[0]
        versions = list_model_versions(model_name)
        
        if versions:
            # Get details of latest version
            latest_version = versions[0]['version']
            get_model_version_details(model_name, latest_version)
            
            # If there are multiple versions, compare them
            if len(versions) >= 2:
                version1 = versions[0]['version']
                version2 = versions[1]['version']
                compare_model_versions(model_name, version1, version2)
            
            # Example promotion (commented out by default)
            # promote_model_to_production(model_name, latest_version)
            
            # Example deletion (commented out by default)
            # if len(versions) > 2:
            #     delete_model_version(model_name, versions[-1]['version'])
    else:
        print("\nNo models found. Please train and register a model first.")
        print("Run the training example: python examples/train_example.py")


if __name__ == "__main__":
    main()
