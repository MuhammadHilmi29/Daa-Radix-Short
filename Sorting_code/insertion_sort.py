def insertion_sort(arr):
    n = len(arr)
    for i in range(1, n):
        key = arr[i]
        j = i - 1

        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]
            j -= 1

        arr[j + 1] = key
<<<<<<< HEAD

    return arr
=======
        
    return arr
>>>>>>> aa4fd27d39241e3aa30c5e90195f22aa371aff4a
