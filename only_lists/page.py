"""Lists feature - State and UI components for list management."""
import reflex as rx
from typing import Dict, List, Optional
from datetime import datetime
import uuid
import copy

from only_apps.base_state import AppState
from .models import UserList, ListItem, create_user_list, create_list_item


class ListsState(AppState):
    """State management for the lists feature."""

    # In-memory storage for lists
    user_lists: Dict[str, UserList] = {}

    # UI state
    selected_list_id: Optional[str] = None
    new_list_name: str = ""
    new_item_text: str = ""
    editing_list_id: Optional[str] = None
    editing_list_name: str = ""

    # Explicit setters to resolve deprecation warnings
    def set_new_list_name(self, value: str):
        """Set the new list name."""
        self.new_list_name = value

    def set_editing_list_name(self, value: str):
        """Set the editing list name."""
        self.editing_list_name = value

    def set_new_item_text(self, value: str):
        """Set the new item text."""
        self.new_item_text = value

    @rx.var(cache=True)
    def lists_sorted(self) -> List[UserList]:
        """Get all lists sorted by creation date."""
        return sorted(
            self.user_lists.values(),
            key=lambda x: x["created_at"],
            reverse=True
        )

    @rx.var(cache=True)
    def selected_list(self) -> Optional[UserList]:
        """Get the currently selected list."""
        if self.selected_list_id and self.selected_list_id in self.user_lists:
            return self.user_lists[self.selected_list_id]
        return None

    @rx.var(cache=True)
    def selected_list_items_sorted(self) -> List[ListItem]:
        """Get items from selected list sorted by order."""
        if self.selected_list:
            return sorted(
                self.selected_list["items"],
                key=lambda x: x["order"]
            )
        return []

    # List operations
    @rx.event
    def add_list(self):
        """Create a new list."""
        if not self.new_list_name.strip():
            self.show_toast("Please enter a list name", "warning")
            return

        new_list = create_user_list(self.new_list_name.strip())
        self.user_lists[new_list["id"]] = new_list
        self.selected_list_id = new_list["id"]
        self.new_list_name = ""
        self.show_toast(f"Created list: {new_list['name']}", "success")

    @rx.event
    def remove_list(self, list_id: str):
        """Remove a list by ID."""
        if list_id in self.user_lists:
            list_name = self.user_lists[list_id]["name"]
            del self.user_lists[list_id]

            if self.selected_list_id == list_id:
                self.selected_list_id = None

            self.show_toast(f"Deleted list: {list_name}", "info")

    @rx.event
    def rename_list(self, list_id: str):
        """Rename a list."""
        if not self.editing_list_name.strip():
            self.show_toast("Please enter a list name", "warning")
            return

        if list_id in self.user_lists:
            old_name = self.user_lists[list_id]["name"]
            self.user_lists[list_id]["name"] = self.editing_list_name.strip()
            self.user_lists[list_id]["updated_at"] = datetime.now()
            self.editing_list_id = None
            self.editing_list_name = ""
            self.show_toast(f"Renamed list from '{old_name}' to '{self.user_lists[list_id]['name']}'", "success")

    @rx.event
    def duplicate_list(self, list_id: str):
        """Duplicate a list with all its items."""
        if list_id not in self.user_lists:
            return

        original_list = self.user_lists[list_id]
        new_list = create_user_list(f"{original_list['name']} (Copy)")

        # Deep copy items with new IDs
        new_list["items"] = [
            ListItem(
                id=str(uuid.uuid4()),
                text=item["text"],
                checked=item["checked"],
                created_at=datetime.now(),
                order=item["order"]
            )
            for item in original_list["items"]
        ]

        self.user_lists[new_list["id"]] = new_list
        self.selected_list_id = new_list["id"]
        self.show_toast(f"Duplicated list: {new_list['name']}", "success")

    @rx.event
    def select_list(self, list_id: str):
        """Select a list to view/edit."""
        self.selected_list_id = list_id

    @rx.event
    def start_editing_list(self, list_id: str):
        """Start editing a list name."""
        if list_id in self.user_lists:
            self.editing_list_id = list_id
            self.editing_list_name = self.user_lists[list_id]["name"]

    @rx.event
    def cancel_editing_list(self):
        """Cancel editing a list name."""
        self.editing_list_id = None
        self.editing_list_name = ""

    # Item operations
    @rx.event
    def add_item(self):
        """Add an item to the selected list."""
        if not self.selected_list_id:
            self.show_toast("Please select a list first", "warning")
            return

        if not self.new_item_text.strip():
            self.show_toast("Please enter item text", "warning")
            return

        if self.selected_list_id in self.user_lists:
            current_items = self.user_lists[self.selected_list_id]["items"]
            max_order = max([item["order"] for item in current_items], default=-1)

            new_item = create_list_item(
                self.new_item_text.strip(),
                order=max_order + 1
            )

            self.user_lists[self.selected_list_id]["items"].append(new_item)
            self.user_lists[self.selected_list_id]["updated_at"] = datetime.now()
            self.new_item_text = ""
            self.show_toast("Added item to list", "success")

    @rx.event
    def remove_item(self, item_id: str):
        """Remove an item from the selected list."""
        if not self.selected_list_id or self.selected_list_id not in self.user_lists:
            return

        items = self.user_lists[self.selected_list_id]["items"]
        self.user_lists[self.selected_list_id]["items"] = [
            item for item in items if item["id"] != item_id
        ]
        self.user_lists[self.selected_list_id]["updated_at"] = datetime.now()
        self.show_toast("Removed item from list", "info")

    @rx.event
    def toggle_item_check(self, item_id: str):
        """Toggle the checked status of an item."""
        if not self.selected_list_id or self.selected_list_id not in self.user_lists:
            return

        for item in self.user_lists[self.selected_list_id]["items"]:
            if item["id"] == item_id:
                item["checked"] = not item["checked"]
                self.user_lists[self.selected_list_id]["updated_at"] = datetime.now()
                break

    @rx.event
    def handle_new_list_keydown(self, key: str):
        """Handle keydown events for new list input."""
        if key == "Enter":
            self.add_list()

    @rx.event
    def handle_edit_list_keydown(self, key: str, list_id: str):
        """Handle keydown events for edit list input."""
        if key == "Enter":
            self.rename_list(list_id)
        elif key == "Escape":
            self.cancel_editing_list()

    @rx.event
    def handle_new_item_keydown(self, key: str):
        """Handle keydown events for new item input."""
        if key == "Enter":
            self.add_item()

    @rx.event
    def clear_completed_items(self):
        """Remove all checked items from the selected list."""
        if not self.selected_list_id or self.selected_list_id not in self.user_lists:
            return

        original_count = len(self.user_lists[self.selected_list_id]["items"])
        self.user_lists[self.selected_list_id]["items"] = [
            item for item in self.user_lists[self.selected_list_id]["items"]
            if not item["checked"]
        ]
        removed_count = original_count - len(self.user_lists[self.selected_list_id]["items"])

        if removed_count > 0:
            self.user_lists[self.selected_list_id]["updated_at"] = datetime.now()
            self.show_toast(f"Removed {removed_count} completed items", "info")


# UI Components
def list_item_component(item: ListItem) -> rx.Component:
    """Component for displaying a single list item."""
    return rx.hstack(
        rx.checkbox(
            checked=item["checked"],
            on_change=lambda _: ListsState.toggle_item_check(item["id"]),
            color_scheme=rx.cond(item["checked"], "green", "blue"),
        ),
        rx.text(
            item["text"],
            text_decoration=rx.cond(item["checked"], "line-through", "none"),
            color=rx.cond(item["checked"], "gray.500", "inherit"),
            flex="1",
        ),
        rx.button(
            rx.icon("trash_2", size=16),
            on_click=ListsState.remove_item(item["id"]),
            variant="ghost",
            color_scheme="red",
            size="1",
        ),
        width="100%",
        spacing="2",
        align="center",
        padding="2",
        _hover={"bg": "gray.50", "_dark": {"bg": "gray.800"}},
        border_radius="md",
    )


def list_card(list_data: UserList) -> rx.Component:
    """Card component for displaying a list."""
    is_selected = ListsState.selected_list_id == list_data["id"]
    is_editing = ListsState.editing_list_id == list_data["id"]

    return rx.card(
        rx.vstack(
            rx.cond(
                is_editing,
                rx.hstack(
                    rx.input(
                        value=ListsState.editing_list_name,
                        on_change=ListsState.set_editing_list_name,
                        on_key_down=lambda key: ListsState.handle_edit_list_keydown(key, list_data["id"]),
                        auto_focus=True,
                        size="2",
                        flex="1",
                    ),
                    rx.button(
                        rx.icon("check", size=16),
                        on_click=ListsState.rename_list(list_data["id"]),
                        size="1",
                        color_scheme="green",
                    ),
                    rx.button(
                        rx.icon("x", size=16),
                        on_click=ListsState.cancel_editing_list,
                        size="1",
                        color_scheme="red",
                    ),
                    width="100%",
                ),
                rx.hstack(
                    rx.heading(
                        list_data["name"],
                        size="4",
                        flex="1",
                    ),
                    rx.hstack(
                        rx.button(
                            rx.icon("pencil", size=14),
                            on_click=ListsState.start_editing_list(list_data["id"]),
                            size="1",
                            variant="ghost",
                        ),
                        rx.button(
                            rx.icon("copy", size=14),
                            on_click=ListsState.duplicate_list(list_data["id"]),
                            size="1",
                            variant="ghost",
                        ),
                        rx.button(
                            rx.icon("trash_2", size=14),
                            on_click=ListsState.remove_list(list_data["id"]),
                            size="1",
                            variant="ghost",
                            color_scheme="red",
                        ),
                        spacing="1",
                    ),
                    width="100%",
                    align="center",
                ),
            ),
            rx.text(
                list_data["items"].length(),
                " items",
                size="2",
                color="gray.600",
            ),
            spacing="3",
            width="100%",
        ),
        on_click=ListsState.select_list(list_data["id"]),
        cursor="pointer",
        variant=rx.cond(is_selected, "surface", "classic"),
        style=rx.cond(
            is_selected,
            {"border": "2px solid var(--accent-9)"},
            {"border": "1px solid var(--gray-6)"},
        ),
    )


def lists_sidebar() -> rx.Component:
    """Sidebar showing all lists."""
    return rx.vstack(
        rx.heading("My Lists", size="5"),
        rx.hstack(
            rx.input(
                placeholder="New list name...",
                value=ListsState.new_list_name,
                on_change=ListsState.set_new_list_name,
                on_key_down=ListsState.handle_new_list_keydown,
                size="2",
                flex="1",
            ),
            rx.button(
                rx.icon("plus", size=16),
                "Add",
                on_click=ListsState.add_list,
                size="2",
                color_scheme="green",
            ),
            width="100%",
        ),
        rx.divider(),
        rx.scroll_area(
            rx.vstack(
                rx.foreach(
                    ListsState.lists_sorted,
                    list_card,
                ),
                spacing="2",
                width="100%",
            ),
            height="calc(100% - 150px)",
        ),
        spacing="3",
        padding="4",
        width="100%",
        bg="gray.50",
        _dark={"bg": "gray.900"},
    )


def list_detail_view() -> rx.Component:
    """Main view showing selected list details and items."""
    return rx.cond(
        ListsState.selected_list,
        rx.vstack(
            rx.hstack(
                rx.heading(
                    ListsState.selected_list["name"],
                    size="6",
                    flex="1",
                ),
                rx.button(
                    "Clear Completed",
                    on_click=ListsState.clear_completed_items,
                    size="2",
                    variant="soft",
                    color_scheme="orange",
                    disabled=ListsState.selected_list_items_sorted.length() == 0,
                ),
                width="100%",
                align="center",
            ),
            rx.hstack(
                rx.input(
                    placeholder="Add new item...",
                    value=ListsState.new_item_text,
                    on_change=ListsState.set_new_item_text,
                    on_key_down=ListsState.handle_new_item_keydown,
                    size="3",
                    flex="1",
                ),
                rx.button(
                    rx.icon("plus", size=18),
                    "Add Item",
                    on_click=ListsState.add_item,
                    size="3",
                    color_scheme="blue",
                ),
                width="100%",
            ),
            rx.divider(),
            rx.scroll_area(
                rx.vstack(
                    rx.foreach(
                        ListsState.selected_list_items_sorted,
                        list_item_component,
                    ),
                    spacing="1",
                    width="100%",
                ),
                height="calc(100% - 200px)",
            ),
            spacing="4",
            padding="6",
            width="100%",
        ),
        rx.center(
            rx.vstack(
                rx.icon("list", size=48, color="gray.400"),
                rx.text(
                    "Select a list to view items",
                    size="5",
                    color="gray.500",
                ),
                rx.text(
                    "Create a new list or select an existing one from the sidebar",
                    size="2",
                    color="gray.400",
                ),
                spacing="3",
                align="center",
            ),
            height="100%",
        ),
    )


def lists_page() -> rx.Component:
    """Main page component for the lists feature."""
    return rx.hstack(
        rx.box(
            lists_sidebar(),
            width="350px",
            height="100%",
            border_right="1px solid var(--gray-6)",
        ),
        rx.box(
            list_detail_view(),
            flex="1",
            height="100%",
        ),
        width="100%",
        height="100%",
        spacing="0",
    )
