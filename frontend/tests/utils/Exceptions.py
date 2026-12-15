
class DidNotPerformError(Exception):
    """Exception raised for unperformed action after an action in the browser"""

    def __init__(self, action, target_item, status):
        self.action = action
        self.target_item = target_item
        self.status = status 

        message = (
            f"Action '{action}' on '{target_item}' did not complete as expected. Current target item status: '{status}'"
        )

        super().__init__(message)