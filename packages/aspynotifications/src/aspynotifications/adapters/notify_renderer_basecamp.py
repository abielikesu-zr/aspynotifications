from typing import Any

from aspyplugs.registry import register_plugin

from aspynotifications.adapters.notify_renderer_jinja import Jinja2TemplateRenderer
from aspynotifications.entities.template import Template
from aspynotifications.ports.notification_renderer import NotificationRendererPort


@register_plugin("notification_renderer", "basecamp_campfire")
class BasecampNotificationRenderer(NotificationRendererPort):
    """Render the content expected by the Basecamp Campfire sender."""

    def __init__(self, renderer: Jinja2TemplateRenderer) -> None:
        self._renderer = renderer

    def render(self, template: Template, context: dict[str, Any]) -> dict[str, str]:
        if template.basecamp is None or template.basecamp.content is None:
            raise ValueError(f"Template '{template.name}' has no Basecamp content configuration")

        source = template.basecamp.content
        if source.file is not None:
            content = self._renderer.render(source.file, context)
        elif source.inline is not None:
            content = self._renderer.render_inline(source.inline, context)
        else:
            raise ValueError(f"Template '{template.name}' has no Basecamp content source")

        return {"content": content}
