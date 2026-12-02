import tensorflow as tf
from tensorflow.keras.applications import EfficientNetV2B0
from tensorflow.keras import layers, Model
from training.common.utils import get_augmentation_layer

def build_classifier(num_classes=12, input_shape=(224, 224, 3)):
    inputs = layers.Input(shape=input_shape)
    
    # Augmentation (only active during training automatically)
    x = get_augmentation_layer()(inputs)
    
    # Note: EfficientNetV2B0 includes preprocessing, input should be [0, 255]
    backbone = EfficientNetV2B0(
        include_top=False,
        weights="imagenet",
        input_tensor=x,
        include_preprocessing=True
    )
    
    # Freeze backbone for initial training phase
    backbone.trainable = False
    
    x = backbone.output
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(num_classes, activation="softmax")(x)
    
    model = Model(inputs, outputs, name="FreshScan_Classifier")
    return model, backbone
