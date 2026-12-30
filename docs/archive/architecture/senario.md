## Actors
The application has three main actors:

| Actor | Responsibilities |
|---|---|
| Passenger | Logs in, selects a trip, reports a lost item, communicates with AI and support. |
| Support Agent | Reviews cases, communicates with passengers, registers found items, compares reports, reserves items and records delivery. |
| AI Assistant | Asks passengers additional questions, streams responses and summarizes conversations for support agents. |


The main business workflow is:

```text
Passenger
    |
    v
Login
    |
    v
Select Trip
    |
    v
Create Lost Item Report
    |
    v
AI Assistant <----> Passenger
    |
    v
Request Human Support
    |
    v
Support Dashboard
    |
    v
Agent Accepts Case
    |
    v
Agent Contacts Driver
    |
    v
Register Found Item
    |
    v
Compare Passenger Report & Driver Report
    |
    v
Reserve Item for Passenger
    |
    v
Confirm Delivery
    |
    v
Close Case
```