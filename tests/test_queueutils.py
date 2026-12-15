import pytest

from boltons.queueutils import SortedPriorityQueue, HeapPriorityQueue


def _test_priority_queue(queue_type):
    pq = queue_type()
    item1 = 'a'
    item2 = 'b'
    item3 = 'c'
    pq.add(item1)
    pq.remove(item1)

    # integer priorities
    pq.add(item1, 2)
    pq.add(item2, 9)
    pq.add(item3, 7)
    assert len(pq) == 3
    assert item2 == pq.pop()
    assert len(pq) == 2
    assert item3 == pq.pop()
    assert len(pq) == 1
    assert item1 == pq.pop()
    assert len(pq) == 0

    # float priorities
    pq.add(item1, 0.2)
    pq.add(item2, 0.9)
    pq.add(item3, 0.7)
    assert len(pq) == 3
    assert item2 == pq.pop()
    assert len(pq) == 2
    assert item3 == pq.pop()
    assert len(pq) == 1
    assert item1 == pq.pop()
    assert len(pq) == 0

    try:
        pq.pop()
    except IndexError:
        pass
    else:
        assert False, 'priority queue should be empty'
    return


def test_heap_queue():
    _test_priority_queue(HeapPriorityQueue)


def test_sorted_queue():
    _test_priority_queue(SortedPriorityQueue)


@pytest.mark.parametrize('queue_type', [HeapPriorityQueue, SortedPriorityQueue])
@pytest.mark.parametrize('lower', [2**53, -2**53 - 1, 10**400, -10**400],
                         ids=['positive-rounded', 'negative-rounded',
                              'positive-overflow', 'negative-overflow'])
def test_integer_priority_preserves_order(queue_type, lower):
    pq = queue_type()
    # Insert the lower priority first so rounding cannot hide behind FIFO order.
    pq.add('lower', lower)
    pq.add('higher', lower + 1)
    assert pq.pop() == 'higher'
    assert pq.pop() == 'lower'
    assert len(pq) == 0


@pytest.mark.parametrize('queue_type', [HeapPriorityQueue, SortedPriorityQueue])
def test_integer_priority_update_preserves_order(queue_type):
    pq = queue_type()
    pq.add('first', 2**53)
    pq.add('updated', 0)
    pq.add('updated', 2**53 + 1)
    assert len(pq) == 2
    assert pq.peek() == 'updated'
    assert pq.pop() == 'updated'
    assert pq.pop() == 'first'
    assert pq.pop(None) is None


@pytest.mark.parametrize('queue_type', [HeapPriorityQueue, SortedPriorityQueue])
def test_mixed_priority_types_and_ties(queue_type):
    pq = queue_type()
    priorities = [None, -1, 1.5, '2.5', 2, 2.0, True, False]
    for task, priority in enumerate(priorities):
        pq.add(task, priority)
    assert [pq.pop() for _ in priorities] == [3, 4, 5, 2, 6, 0, 7, 1]


@pytest.mark.parametrize('queue_type', [HeapPriorityQueue, SortedPriorityQueue])
def test_custom_priority_key_receives_original_value(queue_type):
    seen = []

    def priority_key(value):
        seen.append(value)
        return value

    pq = queue_type(priority_key=priority_key)
    pq.add('higher', 10**400 + 1)
    pq.add('lower', 10**400)
    assert seen == [10**400 + 1, 10**400]
    assert pq.pop() == 'lower'
    assert pq.pop() == 'higher'
