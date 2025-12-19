import pandas as pd
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Embedding, Flatten, Concatenate, Dense
from .models import Penilaian, Produk

def get_ncf_recommendations(user_id):
    # 1. AMBIL DATA
    ratings = list(Penilaian.objects.all().values('pengguna_id', 'produk_id', 'rating'))
    df = pd.DataFrame(ratings)

    # Minimal 5 rating di sistem agar bisa jalan
    if len(df) < 5: 
        return []

    # 2. ENCODING
    user_ids = df['pengguna_id'].unique().tolist()
    product_ids = df['produk_id'].unique().tolist()
    
    user2user_encoded = {x: i for i, x in enumerate(user_ids)}
    product2product_encoded = {x: i for i, x in enumerate(product_ids)}
    product_encoded2product = {i: x for i, x in enumerate(product_ids)}

    df['user'] = df['pengguna_id'].map(user2user_encoded)
    df['product'] = df['produk_id'].map(product2product_encoded)

    num_users = len(user2user_encoded)
    num_products = len(product_encoded2product)

    # 3. MODEL ARSITEKTUR (MLP)
    user_input = Input(shape=(1,), name='user_input')
    prod_input = Input(shape=(1,), name='prod_input')

    user_embedding = Embedding(num_users, 10, name='user_embedding')(user_input)
    prod_embedding = Embedding(num_products, 10, name='prod_embedding')(prod_input)

    user_vec = Flatten()(user_embedding)
    prod_vec = Flatten()(prod_embedding)

    concat = Concatenate()([user_vec, prod_vec])
    dense1 = Dense(32, activation='relu')(concat)
    output = Dense(1, activation='sigmoid')(Dense(16, activation='relu')(dense1))

    model = Model(inputs=[user_input, prod_input], outputs=output)
    model.compile(optimizer='adam', loss='mse')

    # 4. TRAINING
    model.fit([df['user'], df['product']], df['rating'], epochs=5, verbose=0)

    # 5. PREDIKSI
    produk_dirating = df[df['pengguna_id'] == user_id]['produk_id'].values
    semua_produk = Produk.objects.exclude(id__in=produk_dirating)
    
    if not semua_produk.exists() or user_id not in user2user_encoded:
        return []

    valid_products = [p for p in semua_produk if p.id in product2product_encoded]
    if not valid_products:
        return []

    user_enc = user2user_encoded[user_id]
    pred_user = np.array([user_enc] * len(valid_products))
    pred_prod = np.array([product2product_encoded[p.id] for p in valid_products])

    predictions = model.predict([pred_user, pred_prod], verbose=0)
    top_indices = predictions.flatten().argsort()[-5:][::-1]
    
    rekomendasi_final = []
    for idx in top_indices:
        real_prod_id = product_encoded2product[pred_prod[idx]]
        rekomendasi_final.append(Produk.objects.get(id=real_prod_id))

    return rekomendasi_final