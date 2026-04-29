import time

class TaskSorter:
    """
    DSA Project Module: Custom Sorting Algorithms.
    Implements standard sorting algorithms to be used by the Todo App.
    """
    
    @staticmethod
    def get_key(task, sort_by):
        """Helper to get the sorting key based on criteria."""
        if sort_by == "Due Date":
            # Priority tie-breaker: High=0, Medium=1, Low=2
            priority_val = {"high": 0, "medium": 1, "low": 2}.get(task.priority, 1)
            return (task.due_date or "z9999-99-99", priority_val)
        elif sort_by == "Alphabetical":
            return task.title.lower()
        else: # Priority
            # Priority: High=3, Medium=2, Low=1
            priority_map = {"high": 3, "medium": 2, "low": 1}
            # Reverse sort logic requires negative for ascending algorithms
            return (-priority_map.get(task.priority, 0), task.created_at)

    @staticmethod
    def merge_sort(tasks, sort_by):
        """Merge Sort implementation. Time Complexity: O(n log n)"""
        start_time = time.perf_counter()
        
        def merge(left, right):
            result = []
            i = j = 0
            while i < len(left) and j < len(right):
                if TaskSorter.get_key(left[i], sort_by) <= TaskSorter.get_key(right[j], sort_by):
                    result.append(left[i])
                    i += 1
                else:
                    result.append(right[j])
                    j += 1
            result.extend(left[i:])
            result.extend(right[j:])
            return result

        def sort(arr):
            if len(arr) <= 1:
                return arr
            mid = len(arr) // 2
            left = sort(arr[:mid])
            right = sort(arr[mid:])
            return merge(left, right)

        sorted_tasks = sort(tasks)
        elapsed = time.perf_counter() - start_time
        return sorted_tasks, elapsed

    @staticmethod
    def quick_sort(tasks, sort_by):
        """Quick Sort implementation. Time Complexity: O(n log n)"""
        start_time = time.perf_counter()
        
        def sort(arr):
            if len(arr) <= 1:
                return arr
            pivot = arr[len(arr) // 2]
            pivot_key = TaskSorter.get_key(pivot, sort_by)
            left = [x for x in arr if TaskSorter.get_key(x, sort_by) < pivot_key]
            middle = [x for x in arr if TaskSorter.get_key(x, sort_by) == pivot_key]
            right = [x for x in arr if TaskSorter.get_key(x, sort_by) > pivot_key]
            return sort(left) + middle + sort(right)

        sorted_tasks = sort(tasks)
        elapsed = time.perf_counter() - start_time
        return sorted_tasks, elapsed

    @staticmethod
    def bubble_sort(tasks, sort_by):
        """Bubble Sort implementation. Time Complexity: O(n^2)"""
        start_time = time.perf_counter()
        arr = tasks.copy()
        n = len(arr)
        for i in range(n):
            swapped = False
            for j in range(0, n - i - 1):
                if TaskSorter.get_key(arr[j], sort_by) > TaskSorter.get_key(arr[j + 1], sort_by):
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
                    swapped = True
            if not swapped:
                break
        elapsed = time.perf_counter() - start_time
        return arr, elapsed
