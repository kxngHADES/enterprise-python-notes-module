"""
MVC Pattern — Playground
=========================
A complete Model-View-Controller implementation simulating a bug tracker.
Run it and interact via the command line.
"""


# ==============================================================================
# MODEL — Business Logic & Data
# ==============================================================================

class BugModel:
    """The Model: manages bug data and business logic."""

    def __init__(self):
        self._bugs = {}
        self._next_id = 1

    def create(self, title, description, severity, reporter):
        bug = {
            "id": self._next_id,
            "title": title,
            "description": description,
            "severity": severity,
            "reporter": reporter,
            "status": "open",
        }
        self._bugs[self._next_id] = bug
        self._next_id += 1
        return bug

    def get_all(self, status=None):
        bugs = list(self._bugs.values())
        if status:
            bugs = [b for b in bugs if b["status"] == status]
        return bugs

    def get_by_id(self, bug_id):
        return self._bugs.get(bug_id)

    def update_status(self, bug_id, status):
        bug = self._bugs.get(bug_id)
        if bug:
            valid_statuses = ("open", "in_progress", "resolved", "closed")
            if status not in valid_statuses:
                raise ValueError(f"Invalid status: {status}. Valid: {valid_statuses}")
            bug["status"] = status
            return bug
        return None

    def search(self, term):
        term = term.lower()
        return [
            b for b in self._bugs.values()
            if term in b["title"].lower() or term in b["description"].lower()
        ]

    def count_by_status(self):
        counts = {"open": 0, "in_progress": 0, "resolved": 0, "closed": 0}
        for bug in self._bugs.values():
            counts[bug["status"]] += 1
        return counts


# ==============================================================================
# VIEW — Presentation Logic
# ==============================================================================

class BugView:
    """The View: handles all output presentation."""

    HEADER = """
+=============================================+
|        BUG TRACKER -- MVC Demo              |
+=============================================+
"""

    MENU = """
Commands:
  list [status]         - List bugs (optional: open/in_progress/resolved/closed)
  show <id>             - Show bug details
  create                - Create a new bug (interactive)
  update <id> <status>  - Update bug status
  search <term>         - Search bugs by title/description
  stats                 - Show status summary
  help                  - Show this menu
  quit                  - Exit
"""

    @staticmethod
    def render_list(bugs):
        if not bugs:
            return "  [No bugs found]"
        lines = []
        for b in bugs:
            lines.append(
                "  [{id}] {title}  |  {severity:8}  |  {status}"
                .format(**b)
            )
        return "\n".join(lines)

    @staticmethod
    def render_detail(bug):
        if not bug:
            return "  [Bug not found]"
        return (
            "\n  +-------------------------------------\n"
            "  | Bug #{id}\n"
            "  | {title}\n"
            "  |-------------------------------------\n"
            "  | Description: {description}\n"
            "  | Severity:    {severity}\n"
            "  | Reporter:    {reporter}\n"
            "  | Status:      {status}\n"
            "  +-------------------------------------"
        ).format(**bug)

    @staticmethod
    def render_stats(counts):
        lines = []
        for status, count in counts.items():
            bar = "#" * count
            lines.append(f"  {status:12}: {count}  {bar}")
        total = sum(counts.values())
        lines.append(f"  {'-' * 20}")
        lines.append(f"  {'Total':12}: {total}")
        return "\n".join(lines)

    @staticmethod
    def render_message(msg):
        return f"  [{msg}]"

    @staticmethod
    def render_error(msg):
        return f"  [ERROR] {msg}"


# ==============================================================================
# CONTROLLER — Mediates between Model and View
# ==============================================================================

class BugController:
    """The Controller: handles user input, coordinates Model and View."""

    def __init__(self, model, view):
        self.model = model
        self.view = view

    def list_bugs(self, status=None):
        bugs = self.model.get_all(status)
        return self.view.render_list(bugs)

    def show_bug(self, bug_id):
        bug = self.model.get_by_id(bug_id)
        return self.view.render_detail(bug)

    def create_bug(self, title, description, severity, reporter):
        bug = self.model.create(title, description, severity, reporter)
        return self.view.render_detail(bug)

    def update_bug(self, bug_id, status):
        try:
            bug = self.model.update_status(bug_id, status)
            if bug:
                return self.view.render_detail(bug)
            return self.view.render_error("Bug not found")
        except ValueError as e:
            return self.view.render_error(str(e))

    def search_bugs(self, term):
        bugs = self.model.search(term)
        if not bugs:
            return self.view.render_message(f"No bugs matching '{term}'")
        return self.view.render_list(bugs)

    def show_stats(self):
        counts = self.model.count_by_status()
        return self.view.render_stats(counts)

    def seed_data(self):
        """Add some sample bugs to play with."""
        sample = [
            ("Login page crashes on submit", "Form submission causes 500 error", "Critical", "Alice"),
            ("Password reset email not sent", "SMTP timeout after 30 seconds", "Major", "Bob"),
            ("Button alignment off in mobile view", "Submit button overlaps footer on iPhone", "Minor", "Charlie"),
            ("User profile image not updating", "Cache not invalidated after upload", "Major", "Alice"),
            ("Typo in welcome message", "Should be 'Welcome' not 'Welcom'", "Minor", "Dave"),
        ]
        for title, desc, severity, reporter in sample:
            self.model.create(title, desc, severity, reporter)
        return self.view.render_message(f"Seeded {len(sample)} sample bugs")


# ==============================================================================
# APPLICATION — Request Router (the "front controller")
# ==============================================================================

class Application:
    """Routes user commands to the appropriate controller action."""

    def __init__(self, controller):
        self.controller = controller
        self.running = True

    def run(self):
        print(self.controller.view.HEADER)
        print(self.controller.seed_data())
        print(self.controller.view.MENU)

        while self.running:
            try:
                cmd = input("\n> ").strip()
                self.execute(cmd)
            except KeyboardInterrupt:
                print("\n  Goodbye!")
                self.running = False
            except Exception as e:
                print(self.controller.view.render_error(str(e)))

    def execute(self, cmd):
        if not cmd or cmd == "help":
            print(self.controller.view.MENU)
            return

        parts = cmd.split()
        action = parts[0]

        if action == "quit":
            print(self.controller.view.render_message("Goodbye!"))
            self.running = False

        elif action == "list":
            status = parts[1] if len(parts) > 1 else None
            print(self.controller.list_bugs(status))

        elif action == "show":
            if len(parts) < 2:
                print(self.controller.view.render_error("Usage: show <id>"))
                return
            print(self.controller.show_bug(int(parts[1])))

        elif action == "create":
            print("  Enter bug details (leave blank to cancel):")
            title = input("  Title: ").strip()
            if not title:
                print(self.controller.view.render_message("Cancelled"))
                return
            description = input("  Description: ").strip()
            severity = input("  Severity [Critical/Major/Minor]: ").strip() or "Minor"
            reporter = input("  Reporter: ").strip() or "Anonymous"
            print(self.controller.create_bug(title, description, severity, reporter))
            print(self.controller.view.render_message("Bug created!"))

        elif action == "update":
            if len(parts) < 3:
                print(self.controller.view.render_error("Usage: update <id> <status>"))
                return
            bug_id = int(parts[1])
            status = parts[2]
            print(self.controller.update_bug(bug_id, status))

        elif action == "search":
            if len(parts) < 2:
                print(self.controller.view.render_error("Usage: search <term>"))
                return
            term = " ".join(parts[1:])
            print(self.controller.search_bugs(term))

        elif action == "stats":
            print(self.controller.show_stats())

        else:
            print(self.controller.view.render_error(f"Unknown command: {action}"))
            print("  Type 'help' for available commands.")


# ==============================================================================
# RUN
# ==============================================================================

if __name__ == "__main__":
    model = BugModel()
    view = BugView()
    controller = BugController(model, view)
    app = Application(controller)
    app.run()
