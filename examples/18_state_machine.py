"""Model a state machine using a door

Run on: PC or ESP32
Setup: None.
Expected: CLOSED -> OPEN -> CLOSED.
Try it: Add an event that is ignored in the current state.
"""

state = "CLOSED"
print(state)
for event in ("open", "open", "close"):
    if state == "CLOSED" and event == "open":
        state = "OPEN"
    elif state == "OPEN" and event == "close":
        state = "CLOSED"
    print(event, "->", state)
