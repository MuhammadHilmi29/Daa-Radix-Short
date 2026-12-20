from .insertion_sort import insertion_sort
from .counting_sort import counting_sort
from .radix_sort import radix_sort


def extract_features(arr):
    if len(arr) < 2:
        return {"jumlah": len(arr), "rentang": 0, "terurut": True}

    jumlah_tidak_urut = 0
    for i in range(1, len(arr)):
        if arr[i] < arr[i - 1]:
            jumlah_tidak_urut += 1

    return {
        "jumlah": len(arr),
        "rentang": max(arr) - min(arr),
        "terurut": jumlah_tidak_urut <= len(arr) * 0.1
    }


def adaptive_hybrid_sort(data, key=None, reverse=False):
    if len(data) <= 1:
        return data[:]


    if key is not None:
        nilai = [int(key(item)) for item in data]
        pengali = -1 if reverse else 1
        angka = [pengali * nilai[i] * (len(data) + 1) + i for i in range(len(data))]
        hasil_angka = adaptive_hybrid_sort(angka)
        posisi = {angka[i]: data[i] for i in range(len(data))}
        return [posisi[x] for x in hasil_angka]

    arr = data[:]
    fitur = extract_features(arr)


    if fitur["jumlah"] <= 32 or fitur["terurut"]:
        return insertion_sort(arr)

    if fitur["rentang"] <= max(1000, fitur["jumlah"] * 10):
        return counting_sort(arr)

    return radix_sort(arr)


AHS = adaptive_hybrid_sort
