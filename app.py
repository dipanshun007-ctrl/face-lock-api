from flask import Flask, request, jsonify
from flask_cors import CORS
import face_recognition
import numpy as np
import base64
import cv2

app = Flask(__name__)
CORS(app) # Allows our frontend to talk to our backend safely

# In a real app, you would load this from your secure database
# For this example, let's assume we already have an encoding for "Admin"
known_admin_encoding = np.zeros(128) # Placeholder for the 128-d vector

@app.route('/api/login', methods=['POST'])
def login_api():
    try:
        # 1. Receive the image from the website
        data = request.json
        image_data = data.get('image') # This arrives as a Base64 string
        
        if not image_data:
            return jsonify({"status": "error", "message": "No image provided"}), 400

        # 2. Decode the Base64 image back into a format OpenCV/Python can read
        encoded_data = image_data.split(',')[1]
        nparr = np.frombuffer(base64.b64decode(encoded_data), np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Convert BGR (OpenCV) to RGB (face_recognition)
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        # 3. Process the face
        face_locations = face_recognition.face_locations(rgb_img)
        face_encodings = face_recognition.face_encodings(rgb_img, face_locations)

        if len(face_encodings) == 0:
            return jsonify({"status": "denied", "message": "No face detected"}), 200
            
        unknown_encoding = face_encodings[0]
        
        # 4. Compare with our database
        distance = face_recognition.face_distance([known_admin_encoding], unknown_encoding)[0]
        
        if distance <= 0.5:
            return jsonify({"status": "success", "message": "Welcome back, Admin!"}), 200
        else:
            return jsonify({"status": "denied", "message": "Face not recognized."}), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    # Run the server on port 5000
    app.run(port=5000, debug=True)