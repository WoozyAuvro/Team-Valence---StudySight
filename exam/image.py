import cv2
import numpy as np
from keras.models import Sequential
from keras.layers import Conv2D

def create_srcnn_model():
    model = Sequential()
    model.add(Conv2D(filters=128, kernel_size=(9, 9), padding='same', activation='relu', input_shape=(None, None, 3)))
    model.add(Conv2D(filters=64, kernel_size=(3, 3), padding='same', activation='relu'))
    model.add(Conv2D(filters=3, kernel_size=(5, 5), padding='same'))
    return model

def upscale_image_srcnn(image_path, model):
    # Read the image
    image = cv2.imread(image_path)
    
    # Normalize pixel values to range [0, 1]
    image = image / 255.0
    
    # Reshape the image for SRCNN input
    image_input = np.expand_dims(image, axis=0)
    
    # Perform super-resolution using SRCNN
    sr_image = model.predict(image_input)
    
    # Denormalize pixel values
    sr_image = np.clip(sr_image[0], 0, 1) * 255.0
    
    # Convert back to uint8
    sr_image = sr_image.astype(np.uint8)
    
    return sr_image

# Create and load the SRCNN model
srcnn_model = create_srcnn_model()
srcnn_model.load_weights("srcnn_weights.h5")  # You need to have trained weights saved in a file

# Example usage
input_image_path = "input_image.jpg"
upscaled_image = upscale_image_srcnn(input_image_path, srcnn_model)

# Save the upscaled image
cv2.imwrite("upscaled_image.jpg", upscaled_image)
