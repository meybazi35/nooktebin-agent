"""Allow-listed tools exposed to agents; no shell, approval or arbitrary URL execution."""
class ToolRegistry:
    def __init__(self, store, project_id):
        self.store = store
        self.project_id = project_id
        self._tools = {
            "search_shared_resources": self._search_resources,
            "request_missing_asset": self._request_asset,
        }

    def names(self):
        return sorted(self._tools)

    def call(self, name, arguments):
        if name not in self._tools:
            raise ValueError(f"Tool is not allow-listed: {name}")
        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be an object")
        return self._tools[name](arguments)

    def _search_resources(self, args):
        return self.store.search_resources(
            query=str(args.get("query", "")), kind=args.get("kind"),
            project_id=self.project_id, topics=args.get("topics"), tags=args.get("tags"),
            limit=args.get("limit", 30)
        )

    def _request_asset(self, args):
        request = dict(args)
        request.setdefault("requested_by", "agent-tool")
        request_id, created = self.store.add_asset_request(self.project_id, request)
        return {"request_id": request_id, "created": created}
