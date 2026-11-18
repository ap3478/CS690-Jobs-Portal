"""The portal: server-rendered pages for applicants, recruiters and hiring managers
(docs/design/portal.md). `install(app)` adds its routes, static files and handlers to the API app."""
from jobsboard.web.routes import install

__all__ = ["install"]
