from flask import Flask, request, jsonify
import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
PORT = 8888
DATA_LOCATION = './data.json'

@app.route('/address', methods=['GET'])
def get_address():
    # Get lat/lon from query parameters OR use fallback defaults
    lat = request.args.get('lat', 6.6778)
    lon = request.args.get('lon', 3.1654)
    
    # Get API key from environment variables
    access_key = os.getenv('YOUR_API_KEY')
    
    if not access_key:
        return jsonify({'error': 'API key not found in environment variables'}), 500
    
    # Build the API URL
    url = f"http://api.positionstack.com/v1/reverse?access_key={access_key}&query={lat},{lon}"
    
    try:
        # Make the API request
        response = requests.get(url)
        data = response.json()
        
        # Check if we got valid data back
        if data and 'data' in data and len(data['data']) > 0:
            full_address = data['data'][0]['label']
            
            # Save result locally (optional persistence)
            result = {'fullAddress': full_address}
            with open(DATA_LOCATION, 'w') as f:
                json.dump(result, f, indent=2)
            
            # Return the address
            return jsonify({'address': full_address})
        else:
            return jsonify({'error': 'No address found'}), 404
            
    except requests.exceptions.RequestException as e:
        print(f"Error fetching address: {str(e)}")
        return jsonify({'error': 'Server error'}), 500
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        return jsonify({'error': 'Server error'}), 500

@app.route('/', methods=['GET'])
def home():
    return 'Positionstack Reverse Geocoding API is running...'

if __name__ == '__main__':
    print(f"🚀 Server running on http://localhost:{PORT}")
    app.run(host='0.0.0.0', port=PORT, debug=True)