## Диаграмма классов

Классы `Stack` (стек) и `Queue` (очередь) наследуются от единого предка - класса `Container`, фактически являющегося абстрактным и содержащего объявления методов `is_empty`, `push`, `peek` и `pop`.

Реализация этих методов в классах `Stack` и `Queue` различается и зависит от используемой структуры данных: `Stack` построен на односвязном списке (класс `LinkedList`), а `Queue` - на двусвязном списке (класс `DoublyLinkedList`).

```mermaid
classDiagram
    class Container {
        +is_empty() bool
        +push(value) None
        +peek() value
        +pop() value
    }

    class Stack {
        -LinkedList _items
        +is_empty() bool
        +push(value)
        +peek() value
        +pop() value
    }

    class Queue {
        +DoublyLinkedList list
        +is_empty() bool
        +enqueue(value)
        +dequeue() value
        +push(value)
        +peek() value
        +pop() value
    }

    class LinkedList {
        +ListNode head
        +int size
        +append(value)
        +insert(index, value)
        +remove(value)
        +index(value)
        +__iter__() LinkedListIterator
    }

    class ListNode {
        +value
        +ListNode next
    }

    class DoublyLinkedList {
        +DoublyListNode head
        +DoublyListNode tail
        +int size
        +append(value)
        +insert(index, value)
        +remove(value)
        +index(value)
        +__iter__()
        +__reversed__()
    }

    class DoublyListNode {
        +value
        +DoublyListNode prev
        +DoublyListNode next
    }

    Container <|-- Stack
    Container <|-- Queue
    Stack "1" *-- "1" LinkedList
    Queue "1" *-- "1" DoublyLinkedList
    LinkedList "1" *-- "0..*" ListNode
    DoublyLinkedList "1" *-- "0..*" DoublyListNode
    ListNode --> ListNode : next
    DoublyListNode --> DoublyListNode : prev, next
```
