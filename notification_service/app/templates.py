from jinja2 import Template
from .models import EmailTemplate

class TemplateRenderer:
    @staticmethod
    def render_template(template: EmailTemplate, payload: dict) -> tuple[str, str]:
        """Render email subject and body using Jinja2 templates"""
        try:
            subject_template = Template(template.subject)
            body_template = Template(template.body)
            
            subject = subject_template.render(**payload)
            body = body_template.render(**payload)
            
            return subject, body
        except Exception as e:
            raise ValueError(f"Template rendering error: {str(e)}")