def siapkan_data_urut(df, kolom="kategori_pekerjaan"):
    data = []
    values = df[kolom].tolist()

    for i in range(len(values)):
        val = str(values[i]).strip().lower()
        data.append((val, i))

    data.sort()
    return data


def binary_search(data, target):
    target = str(target).strip().lower()
    left = 0
    right = len(data) - 1
    found = -1

    while left <= right:
        mid = (left + right) // 2
        if data[mid][0] == target:
            found = mid
            break
        elif data[mid][0] < target:
            left = mid + 1
        else:
            right = mid - 1

    if found == -1:
        return []

    result = [data[found][1]]

    i = found - 1
    while i >= 0 and data[i][0] == target:
        result.append(data[i][1])
        i -= 1

    j = found + 1
    while j < len(data) and data[j][0] == target:
        result.append(data[j][1])
        j += 1

    result.sort()
    return result


def cari_kategori(df, data, kategori):
    idx_list = binary_search(data, kategori)
    return df.iloc[idx_list].reset_index(drop=True)