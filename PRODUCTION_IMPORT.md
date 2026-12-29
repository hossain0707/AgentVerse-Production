# Production import

Uploaded through the authenticated GitHub API. The API import uses new commits. Complete original and local development history is preserved as base64 in history/AgentVerse-Production.bundle.base64. Decode using Python: `python -c "import base64,pathlib; pathlib.Path('AgentVerse-Production.bundle').write_bytes(base64.b64decode(pathlib.Path('history/AgentVerse-Production.bundle.base64').read_text()))"`, then use `git bundle verify AgentVerse-Production.bundle` inside a Git repository.

Original source: 8e110e5b2225ceb514ead0858bf57884897819e8. Production local head: 903d910. No original repository modifications or deployments.
