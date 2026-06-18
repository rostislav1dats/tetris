import sys

# Глобальные переменные для дерева отрезков
# tree_min хранит минимальное значение в узле
tree_min = []
# Переменная для хранения размера исходного массива касс
num_cashes = 0

def build_tree(arr, node, start, end):
    """Строит дерево отрезков для поиска минимума (Тип 2)"""
    if start == end:
        tree_min[node] = arr[start]
        return
    mid = (start + end) // 2
    build_tree(arr, 2 * node, start, mid)
    build_tree(arr, 2 * node + 1, mid + 1, end)
    tree_min[node] = min(tree_min[2 * node], tree_min[2 * node + 1])

def update_point(node, start, end, idx, val):
    """Обновляет значение в одной конкретной кассе (листе) и пересчитывает предков"""
    if start == end:
        tree_min[node] += val
        return
    mid = (start + end) // 2
    if start <= idx <= mid:
        update_point(2 * node, start, mid, idx, val)
    else:
        update_point(2 * node + 1, mid + 1, end, idx, val)
    tree_min[node] = min(tree_min[2 * node], tree_min[2 * node + 1])

def query_min(node, start, end, l, r):
    """Запрос типа 2: поиск минимума на отрезке [l, r] за O(log N)"""
    if r < start or end < l:
        return float('inf') # Возвращаем бесконечность, если отрезок не пересекается
    if l <= start and end <= r:
        return tree_min[node]
    mid = (start + end) // 2
    p1 = query_min(2 * node, start, mid, l, r)
    p2 = query_min(2 * node + 1, mid + 1, end, l, r)
    return min(p1, p2)

def query_max_segment(node, start, end, l, r, k):
    """
    Запрос типа 3: ищет самый длинный непрерывный подотрезок >= k.
    Возвращает кортеж: (max_len, pref_len, suff_len, total_len)
    """
    # Если отрезок вообще не пересекается с запросом
    if r < start or end < l:
        return (0, 0, 0, 0)
        
    # Если узел полностью лежит внутри запроса [l, r]
    if l <= start and end <= r:
        # Оптимизация: если даже минимум в этом узле >= k, то весь отрезок идеален!
        if tree_min[node] >= k:
            length = end - start + 1
            return (length, length, length, length)
        # Если это лист и он подвёл (меньше k)
        if start == end:
            return (0, 0, 0, 1)

    # Разбиваем задачу на детей
    mid = (start + end) // 2
    left_res = query_max_segment(2 * node, start, mid, l, r, k)
    right_res = query_max_segment(2 * node + 1, mid + 1, end, l, r, k)
    
    # Извлекаем данные из результатов левого и правого поддерева
    l_max, l_pref, l_suff, l_total = left_res
    r_max, r_pref, r_current_suff, r_total = right_res
    
    # Считаем общую длину текущего объединенного отрезка
    total_len = l_total + r_total
    
    # Если один из сыновей пустой (не попал в границы l, r)
    if l_total == 0: return right_res
    if r_total == 0: return left_res
    
    # Считаем новый префикс
    if l_pref == l_total:
        pref_len = l_total + r_pref
    else:
        pref_len = l_pref
        
    # Считаем новый суффикс
    if r_current_suff == r_total:
        suff_len = r_total + l_suff
    else:
        suff_len = r_current_suff
        
    # Максимальная длина — это либо внутри левого, либо внутри правого, либо на их стыке
    max_len = max(l_max, r_max, l_suff + r_pref)
    
    return (max_len, pref_len, suff_len, total_len)

def main():
    global tree_min, num_cashes
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    
    N = int(input_data[0])
    Q = int(input_data[1])
    num_cashes = N
    
    # Исходный массив стойкости (1-индексация)
    strength = [0] * (N + 1)
    idx = 2
    for i in range(1, N + 1):
        strength[i] = int(input_data[idx])
        idx += 1
        
    # Выделяем память под дерево отрезков (размер 4 * N обычно хватает с запасом)
    tree_min = [0] * (4 * N)
    build_tree(strength, 1, 1, N)
    
    # Начинаем последовательно обрабатывать набеги алкашей
    for _ in range(Q):
        query_type = int(input_data[idx])
        
        if query_type == 1:
            l = int(input_data[idx+1])
            r = int(input_data[idx+2])
            v = int(input_data[idx+3])
            idx += 4
            # Так как ленивого обновления нет, честно обновляем каждую кассу поодиночке
            for i in range(l, r + 1):
                update_point(1, 1, N, i, v)
                
        elif query_type == 2:
            l = int(input_data[idx+1])
            r = int(input_data[idx+2])
            idx += 3
            print(query_min(1, 1, N, l, r))
            
        elif query_type == 3:
            l = int(input_data[idx+1])
            r = int(input_data[idx+2])
            k = int(input_data[idx+3])
            idx += 4
            # Запрашиваем структуру для отрезка и забираем первый элемент (max_len)
            result = query_max_segment(1, 1, N, l, r, k)
            print(result[0])

if __name__ == '__main__':
    main()