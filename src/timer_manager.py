class TimerManager:
    def __init__(self):
        self.reminders = []

    def add_reminder(self, reminder):
        self.reminders.append(reminder)
        reminder.start()

    def remove_reminder(self, index):
        rem = self.reminders.pop(index)
        rem.stop()

    def update_reminder(self, index, new_rem):
        old = self.reminders[index]
        old.stop()
        self.reminders[index] = new_rem
        if new_rem.enabled:
            new_rem.start()

    def toggle_enabled(self, index):
        rem = self.reminders[index]
        rem.set_enabled(not rem.enabled)

    def stop_all(self):
        for rem in self.reminders:
            rem.stop()

    def get_all(self):
        return self.reminders

    def clear_all(self):
        for rem in self.reminders:
            rem.stop()
        self.reminders.clear()