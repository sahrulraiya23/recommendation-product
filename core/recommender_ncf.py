# core/recommender_ncf.py
import tensorflow as tf
from tensorflow.keras import layers

def create_ncf_model(num_users, num_items):
    # Embedding untuk User & Item sesuai Alur Kerja NCF [cite: 245, 605]
    user_input = layers.Input(shape=(1,))
    item_input = layers.Input(shape=(1,))
    
    # MLP (Multilayer Perceptron) [cite: 246, 585, 609]
    concat = layers.Concatenate()([layers.Embedding(num_users, 10)(user_input), 
                                   layers.Embedding(num_items, 10)(item_input)])
    dense = layers.Dense(16, activation='relu')(concat) # Lapisan non-linear [cite: 610, 612]
    output = layers.Dense(1, activation='sigmoid')(dense)
    
    return tf.keras.Model(inputs=[user_input, item_input], outputs=output)