# UML Class Diagram

This diagram represents the core domain entities of the Patient Voice system and their relationships.

```mermaid
classDiagram
    class User {
        +Integer id
        +String name
        +String email
        +String hashed_password
        +String role
        +String status
        +Integer department_id
        +Datetime created_at
    }

    class Department {
        +Integer id
        +String name
        +String description
    }

    class Category {
        +Integer id
        +String name
        +Integer default_department_id
        +Integer sla_hours
    }

    class Case {
        +Integer id
        +String title
        +String description
        +String status
        +String priority
        +String anonymous_token
        +Integer patient_id
        +Integer category_id
        +Integer department_id
        +Integer assigned_to_id
        +Boolean is_escalated
        +Datetime sla_due_at
        +String resolution_summary
        +String closure_note
    }

    class CaseMessage {
        +Integer id
        +Integer case_id
        +Integer user_id
        +String message
        +Boolean is_internal
        +Datetime created_at
    }

    class CaseEvent {
        +Integer id
        +Integer case_id
        +Integer user_id
        +String action
        +String old_state
        +String new_state
        +String details
        +Datetime created_at
    }

    class Notification {
        +Integer id
        +Integer user_id
        +String title
        +String message
        +String link
        +Boolean is_read
    }

    Department "1" <-- "0..*" User : belongs to
    Department "1" <-- "0..*" Category : defaults to
    Department "1" <-- "0..*" Case : routed to

    User "1" <-- "0..*" Case : created by (patient)
    User "1" <-- "0..*" Case : assigned to (staff)
    
    Category "1" <-- "0..*" Case : categorized as

    Case "1" *-- "0..*" CaseMessage : contains
    User "1" <-- "0..*" CaseMessage : authored by

    Case "1" *-- "0..*" CaseEvent : audited via
    User "1" <-- "0..*" CaseEvent : triggered by

    User "1" *-- "0..*" Notification : receives
```
