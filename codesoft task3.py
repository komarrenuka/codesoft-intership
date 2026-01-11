# =========================
# IMAGE CAPTIONING PROJECT
# =========================

import os
import numpy as np
from tqdm import tqdm

from tensorflow.keras.applications.vgg16 import VGG16, preprocess_input
from tensorflow.keras.preprocessing.image import load_img, img_to_array
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense, LSTM, Embedding, Dropout, add

# =========================
# PATHS (CHANGE THESE)
# =========================
IMAGE_DIR = "Flickr8k_Dataset/"
CAPTION_FILE = "Flickr8k_text/Flickr8k.token.txt"

# =========================
# LOAD & CLEAN CAPTIONS
# =========================
def load_captions(filename):
    captions = {}
    with open(filename, "r") as file:
        for line in file:
            img, caption = line.strip().split("\t")
            img_id = img.split("#")[0]
            caption = caption.lower()
            caption = caption.replace(".", "").replace(",", "")
            caption = "<start> " + caption + " <end>"
            captions.setdefault(img_id, []).append(caption)
    return captions

captions = load_captions(CAPTION_FILE)

# =========================
# FEATURE EXTRACTION (VGG16)
# =========================
vgg = VGG16()
vgg_model = Model(inputs=vgg.inputs, outputs=vgg.layers[-2].output)

def extract_features(directory):
    features = {}
    for img_name in tqdm(os.listdir(directory)):
        path = os.path.join(directory, img_name)
        image = load_img(path, target_size=(224, 224))
        image = img_to_array(image)
        image = np.expand_dims(image, axis=0)
        image = preprocess_input(image)
        feature = vgg_model.predict(image, verbose=0)
        features[img_name] = feature
    return features

image_features = extract_features(IMAGE_DIR)

# =========================
# TOKENIZATION
# =========================
all_captions = []
for cap_list in captions.values():
    all_captions.extend(cap_list)

tokenizer = Tokenizer()
tokenizer.fit_on_texts(all_captions)

vocab_size = len(tokenizer.word_index) + 1
max_length = max(len(c.split()) for c in all_captions)

print("Vocabulary Size:", vocab_size)
print("Max Caption Length:", max_length)

# =========================
# DATA GENERATOR
# =========================
def data_generator(captions, features, tokenizer, max_length, vocab_size):
    while True:
        for img, caps in captions.items():
            feature = features[img][0]
            for caption in caps:
                seq = tokenizer.texts_to_sequences([caption])[0]
                for i in range(1, len(seq)):
                    in_seq = pad_sequences([seq[:i]], maxlen=max_length)[0]
                    out_seq = to_categorical(seq[i], num_classes=vocab_size)
                    yield ([feature, in_seq], out_seq)

# =========================
# CNN + LSTM MODEL
# =========================
image_input = Input(shape=(4096,))
image_layer = Dense(256, activation="relu")(image_input)
image_layer = Dropout(0.5)(image_layer)

text_input = Input(shape=(max_length,))
text_layer = Embedding(vocab_size, 256, mask_zero=True)(text_input)
text_layer = LSTM(256)(text_layer)

decoder = add([image_layer, text_layer])
decoder = Dense(256, activation="relu")(decoder)
output = Dense(vocab_size, activation="softmax")(decoder)

model = Model(inputs=[image_input, text_input], outputs=output)
model.compile(loss="categorical_crossentropy", optimizer="adam")

model.summary()

# =========================
# TRAIN MODEL
# =========================
steps = sum(len(c) for c in captions.values())
generator = data_generator(captions, image_features, tokenizer, max_length, vocab_size)

model.fit(generator, epochs=10, steps_per_epoch=steps)
model.save("image_caption_model.h5")

# =========================
# CAPTION GENERATION
# =========================
def generate_caption(model, tokenizer, photo, max_length):
    caption = "<start>"
    for _ in range(max_length):
        seq = tokenizer.texts_to_sequences([caption])[0]
        seq = pad_sequences([seq], maxlen=max_length)
        yhat = model.predict([photo, seq], verbose=0)
        word_id = np.argmax(yhat)
        word = tokenizer.index_word.get(word_id)
        if word is None:
            break
        caption += " " + word
        if word == "<end>":
            break
    return caption

# =========================
# TEST ON IMAGE
# =========================
img_name = list(image_features.keys())[0]
photo = image_features[img_name]

print("\nGenerated Caption:")
print(generate_caption(model, tokenizer, photo, max_length))
