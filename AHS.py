import math
import os
import time
import numpy as np
import xgboost as xgb
from enum import Enum
from collections import Counter


class State(Enum):
    VALIDASI = "VALIDASI"
    EKSTRAK_FITUR = "EKSTRAK_FITUR"
    PUTUSKAN_FSM = "PUTUSKAN_FSM"
    PUTUSKAN_XGBOOST = "PUTUSKAN_XGBOOST"
    EKSEKUSI_SORT = "EKSEKUSI_SORT"
    SELESAI = "SELESAI"


def cek_hardware():
    return os.cpu_count() or 1


def insertion_sort(array):
    n = len(array)
    for i in range(1, n):
        key = array[i]
        j = i - 1

        while j >= 0 and array[j] > key:
            array[j + 1] = array[j]
            j -= 1

        array[j + 1] = key

    return array


def counting_sort(array, min_val=None, max_val=None):
    if not array:
        return array

    if min_val is None:
        min_val = min(array)
    if max_val is None:
        max_val = max(array)

    key_range = max_val - min_val + 1
    count = [0] * key_range
    output = [0] * len(array)

    for num in array:
        count[num - min_val] += 1

    for i in range(1, key_range):
        count[i] += count[i - 1]

    for num in reversed(array):
        idx = num - min_val
        output[count[idx] - 1] = num
        count[idx] -= 1

    for i in range(len(array)):
        array[i] = output[i]

    return array


def _counting_sort_by_digit(array, exp, base):
    n = len(array)
    output = [0] * n
    count = [0] * base

    if base == 256:
        for num in array:
            digit = (num >> exp) & 0xFF
            count[digit] += 1

        for i in range(1, base):
            count[i] += count[i - 1]

        for num in reversed(array):
            digit = (num >> exp) & 0xFF
            output[count[digit] - 1] = num
            count[digit] -= 1
    else:
        for num in array:
            digit = (num // exp) % base
            count[digit] += 1

        for i in range(1, base):
            count[i] += count[i - 1]

        for num in reversed(array):
            digit = (num // exp) % base
            output[count[digit] - 1] = num
            count[digit] -= 1

    for i in range(n):
        array[i] = output[i]


def _radix_sort_non_negative(array, base=10):
    if len(array) <= 1:
        return array

    max_val = max(array)
    if base == 256:
        shift = 0
        while (max_val >> shift) > 0:
            _counting_sort_by_digit(array, shift, 256)
            shift += 8
    else:
        exp = 1
        while max_val // exp > 0:
            _counting_sort_by_digit(array, exp, base)
            exp *= base

    return array


def radix_sort(array, key_range=None):
    if len(array) <= 1:
        return array

    if key_range is None:
        key_range = max(array) - min(array) + 1

    if key_range > 1_000_000:
        base = 256
    else:
        base = 10

    negatives = [-x for x in array if x < 0]
    positives = [x for x in array if x >= 0]

    sorted_neg = [-x for x in reversed(_radix_sort_non_negative(negatives, base))]
    sorted_pos = _radix_sort_non_negative(positives, base)

    combined = sorted_neg + sorted_pos
    for i in range(len(array)):
        array[i] = combined[i]

    return array


def hitung_entropi(array):
    n = len(array)
    frekuensi = Counter(array).values()
    entropi = 0.0
    for jumlah in frekuensi:
        p = jumlah / n
        entropi -= p * math.log2(p)
    return entropi


def waktu(sort, array, *args):
    data_salinan = array.copy()
    mulai = time.perf_counter()
    sort(data_salinan, *args)
    return time.perf_counter() - mulai


def buat_dataset(jml_sampel=30):
    x_train = []
    y_train = []

    for i in range(jml_sampel):
        n = np.random.randint(1000, 5000)
        tipe = i % 3
        if tipe == 0:
            array = np.random.randint(0, 500, size=n).tolist()
        elif tipe == 1:
            array = np.random.choice([10, 500, 2000000, 5000000], size=n).tolist()
        else:
            array = np.random.randint(0, 2000000, size=n).tolist()

        nilai_min, nilai_max = min(array), max(array)
        k = nilai_max - nilai_min + 1
        h = hitung_entropi(array)

        if k <= 500_000:
            waktu_counting = waktu(counting_sort, array, nilai_min, nilai_max)
        else:
            waktu_counting = float('inf')

        waktu_radix = waktu(radix_sort, array, k)

        pemenang = int(np.argmin([waktu_counting, waktu_radix]))
        x_train.append([n, k, h])
        y_train.append(pemenang)

    return np.array(x_train), np.array(y_train)


def model_xgboost(nama_file="ahs_model.json", jml_sampel=30):
    model = xgb.XGBClassifier(n_estimators=20, max_depth=3, eval_metric='logloss')
    if os.path.exists(nama_file):
        print(f"[Model] Memuat model XGBoost dari '{nama_file}'...")
        model.load_model(nama_file)
    else:
        print(f"[Model] Melatih model XGBoost dengan {jml_sampel} sampel...")
        x_train, y_train = buat_dataset(jml_sampel=jml_sampel)
        model.fit(x_train, y_train)
        model.save_model(nama_file)
        print(f"[Model] Training selesai dan disimpan ke '{nama_file}'.")
    return model


def adaptive_hybrid_sort(array, model_xgb):
    state = State.VALIDASI

    n = k = nilai_min = nilai_max = 0
    h = 0.0
    algoritma = None
    hasil = array.copy()

    while state != State.SELESAI:
        if state == State.VALIDASI:
            for x in array:
                if not isinstance(x, int) or isinstance(x, bool):
                    raise TypeError("Error: Semua elemen harus berupa integer!")
            n = len(array)
            if n < 2:
                state = State.SELESAI
            else:
                state = State.EKSTRAK_FITUR

        elif state == State.EKSTRAK_FITUR:
            nilai_min, nilai_max = min(array), max(array)
            k = nilai_max - nilai_min + 1
            if k == 1:
                state = State.SELESAI
            elif n < 1000:
                state = State.PUTUSKAN_FSM
            else:
                state = State.PUTUSKAN_XGBOOST

        elif state == State.PUTUSKAN_FSM:
            if n <= 20:
                algoritma = 'insertion'
            elif k <= 1000:
                algoritma = 'counting'
            else:
                algoritma = 'radix'
            state = State.EKSEKUSI_SORT

        elif state == State.PUTUSKAN_XGBOOST:
            h = hitung_entropi(array)
            fitur = np.array([[n, k, h]])
            prediksi = model_xgb.predict(fitur)[0]
            algoritma = ['counting', 'radix'][prediksi]
            state = State.EKSEKUSI_SORT

        elif state == State.EKSEKUSI_SORT:
            if algoritma == 'insertion':
                print('Algoritma: INSERTION SORT')
                hasil = insertion_sort(array.copy())
            elif algoritma == 'counting':
                print('Algoritma: COUNTING SORT')
                hasil = counting_sort(array.copy(), nilai_min, nilai_max)
            else:
                jumlah_core = cek_hardware()
                if k > 1_000_000:
                    info_basis = "Basis 256"
                else:
                    info_basis = "Basis 10"
                print(f"Algoritma: RADIX SORT ({info_basis}, {jumlah_core} core)")
                hasil = radix_sort(array.copy(), key_range=k)
            state = State.SELESAI

    return hasil