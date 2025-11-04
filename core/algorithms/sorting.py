import random

def make_array(n: int, pattern: str):
    arr = list(range(1, n + 1))
    if pattern == "Random":
        random.shuffle(arr)
    elif pattern == "Nearly Sorted":
        arr.sort()
        swaps = max(1, n // 10)
        for _ in range(swaps):
            i, j = random.randrange(n), random.randrange(n)
            arr[i], arr[j] = arr[j], arr[i]
    elif pattern == "Reversed":
        arr.sort(reverse=True)
    return arr

def bubble_sort_steps(arr):
    a = list(arr)
    n = len(a)
    steps = []
    for i in range(n):
        swapped_any = False
        for j in range(0, n - i - 1):
            steps.append({"array": list(a), "highlight": (j, j+1), "swapped": False, "sorted_tail": i})
            if a[j] > a[j+1]:
                a[j], a[j+1] = a[j+1], a[j]
                swapped_any = True
                steps.append({"array": list(a), "highlight": (j, j+1), "swapped": True, "sorted_tail": i})
        if not swapped_any:
            steps.append({"array": list(a), "highlight": None, "sorted_tail": n})
            return steps
    steps.append({"array": list(a), "highlight": None, "sorted_tail": n})
    return steps

def insertion_sort_steps(arr):
    a = list(arr)
    steps = [{"array": list(a), "sorted_prefix": 0, "current_index": None}]
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        steps.append({"array": list(a), "sorted_prefix": i, "current_index": i})
        while j >= 0 and a[j] > key:
            steps.append({"array": list(a), "highlight": (j, j+1), "sorted_prefix": i, "swapped": False})
            a[j+1] = a[j]
            j -= 1
            steps.append({"array": list(a), "sorted_prefix": i, "current_index": j+1})
        a[j+1] = key
        steps.append({"array": list(a), "sorted_prefix": i+1, "current_index": j+1})
    steps.append({"array": list(a), "sorted_prefix": len(a)})
    return steps

def selection_sort_steps(arr):
    a = list(arr)
    n = len(a)
    steps = []
    for i in range(n):
        min_idx = i
        steps.append({"array": list(a), "sorted_prefix": i, "min_index": min_idx})
        for j in range(i+1, n):
            steps.append({"array": list(a), "sorted_prefix": i, "min_index": min_idx, "highlight": (min_idx, j)})
            if a[j] < a[min_idx]:
                min_idx = j
                steps.append({"array": list(a), "sorted_prefix": i, "min_index": min_idx})
        a[i], a[min_idx] = a[min_idx], a[i]
        steps.append({"array": list(a), "sorted_prefix": i+1})
    steps.append({"array": list(a), "sorted_prefix": n})
    return steps

def merge_sort_steps(arr):
    a = list(arr)
    steps = [{"array": list(a), "sorted_range": (0, -1)}]

    def merge(l, m, r):
        left = a[l:m+1]
        right = a[m+1:r+1]
        i = j = 0
        k = l
        while i < len(left) and j < len(right):
            steps.append({"array": list(a), "current_index": k, "sorted_range": (l, max(l, k-1))})
            if left[i] <= right[j]:
                a[k] = left[i]
                i += 1
            else:
                a[k] = right[j]
                j += 1
            steps.append({"array": list(a), "current_index": k, "sorted_range": (l, k)})
            k += 1
        while i < len(left):
            steps.append({"array": list(a), "current_index": k, "sorted_range": (l, max(l, k-1))})
            a[k] = left[i]; i += 1
            steps.append({"array": list(a), "current_index": k, "sorted_range": (l, k)})
            k += 1
        while j < len(right):
            steps.append({"array": list(a), "current_index": k, "sorted_range": (l, max(l, k-1))})
            a[k] = right[j]; j += 1
            steps.append({"array": list(a), "current_index": k, "sorted_range": (l, k)})
            k += 1
        steps.append({"array": list(a), "sorted_range": (l, r)})

    def sort(l, r):
        if l >= r:
            steps.append({"array": list(a), "sorted_range": (l, r)})
            return
        m = (l + r) // 2
        sort(l, m)
        sort(m+1, r)
        merge(l, m, r)

    sort(0, len(a)-1)
    steps.append({"array": list(a), "sorted_range": (0, len(a)-1)})
    return steps

def quick_sort_steps(arr):
    a = list(arr)
    steps = [{"array": list(a)}]

    def partition(l, r):
        pivot = a[r]
        pi = l
        steps.append({"array": list(a), "pivot_index": r})
        for j in range(l, r):
            steps.append({"array": list(a), "highlight": (j, r), "pivot_index": r})
            if a[j] <= pivot:
                a[pi], a[j] = a[j], a[pi]
                steps.append({"array": list(a), "highlight": (pi, j), "swapped": True, "pivot_index": r})
                pi += 1
        a[pi], a[r] = a[r], a[pi]
        steps.append({"array": list(a), "highlight": (pi, r), "swapped": True, "pivot_index": pi, "sorted_range": (pi, pi)})
        return pi

    def qs(l, r):
        if l < r:
            p = partition(l, r)
            qs(l, p-1)
            qs(p+1, r)

    qs(0, len(a)-1)
    steps.append({"array": list(a), "sorted_range": (0, len(a)-1)})
    return steps