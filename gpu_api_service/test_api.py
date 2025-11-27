#!/usr/bin/env python3
"""
Script para testar a GPU API
"""
import requests
import sys
import os
from pathlib import Path

def test_health(api_url):
    """Test API health endpoint"""
    print(f"🔍 Testing health endpoint: {api_url}/")
    try:
        response = requests.get(f"{api_url}/", timeout=10)
        response.raise_for_status()
        data = response.json()

        print("✅ API is online!")
        print(f"   Status: {data.get('status')}")
        print(f"   Service: {data.get('service')}")
        print(f"   GPU Available: {data.get('gpu_available')}")
        if data.get('gpu_available'):
            print(f"   GPU Count: {data.get('gpu_count')}")
            print(f"   GPU Name: {data.get('gpu_name')}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_volleyball_detection(api_url, video_path):
    """Test volleyball detection endpoint"""
    print(f"\n🏐 Testing volleyball detection...")

    if not os.path.exists(video_path):
        print(f"❌ Video file not found: {video_path}")
        return False

    try:
        with open(video_path, 'rb') as f:
            files = {'file': (os.path.basename(video_path), f, 'video/mp4')}
            data = {
                'confidence': 0.2,
                'marker': 'circle',
                'color': 'yellow',
                'no_trace': False
            }

            print(f"   Uploading: {video_path}")
            print(f"   This may take a while...")

            response = requests.post(
                f"{api_url}/process/volleyball",
                files=files,
                data=data,
                timeout=600
            )

            response.raise_for_status()

            # Save output
            output_path = f"output_volleyball_{os.path.basename(video_path)}"
            with open(output_path, 'wb') as out_f:
                out_f.write(response.content)

            print(f"✅ Volleyball detection successful!")
            print(f"   Output saved to: {output_path}")
            print(f"   Size: {len(response.content)} bytes")
            return True

    except Exception as e:
        print(f"❌ Volleyball detection failed: {e}")
        return False

def test_player_detection(api_url, video_path):
    """Test player detection endpoint"""
    print(f"\n👥 Testing player detection...")

    if not os.path.exists(video_path):
        print(f"❌ Video file not found: {video_path}")
        return False

    try:
        with open(video_path, 'rb') as f:
            files = {'file': (os.path.basename(video_path), f, 'video/mp4')}
            data = {
                'confidence': 0.7,
                'max_det': 12
            }

            print(f"   Uploading: {video_path}")
            print(f"   This may take a while...")

            response = requests.post(
                f"{api_url}/process/player",
                files=files,
                data=data,
                timeout=600
            )

            response.raise_for_status()

            # Save output
            output_path = f"output_player_{os.path.basename(video_path)}"
            with open(output_path, 'wb') as out_f:
                out_f.write(response.content)

            print(f"✅ Player detection successful!")
            print(f"   Output saved to: {output_path}")
            return True

    except Exception as e:
        print(f"❌ Player detection failed: {e}")
        return False

def main():
    """Main test function"""
    # Configuration
    api_url = os.getenv('GPU_API_URL', 'http://localhost:8000')

    if len(sys.argv) > 1:
        api_url = sys.argv[1]

    print("=" * 60)
    print("VolleyVision GPU API Test Script")
    print("=" * 60)
    print(f"API URL: {api_url}")
    print()

    # Test health
    if not test_health(api_url):
        print("\n❌ API is not accessible. Please check:")
        print("   1. Is the API running?")
        print("   2. Is the URL correct?")
        print("   3. Is there a firewall blocking the connection?")
        sys.exit(1)

    # Ask for video file
    video_path = input("\n📹 Enter path to test video (or press Enter to skip): ").strip()

    if video_path and os.path.exists(video_path):
        # Test volleyball detection
        test_volleyball_detection(api_url, video_path)

        # Test player detection
        test_player_detection(api_url, video_path)
    elif video_path:
        print(f"❌ File not found: {video_path}")
    else:
        print("⏭️  Skipping video processing tests")

    print("\n" + "=" * 60)
    print("Testing complete!")
    print("=" * 60)

if __name__ == "__main__":
    main()
