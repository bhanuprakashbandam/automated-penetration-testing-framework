from typing import Any, Dict, List


class ResultNormalizer:
    REQUIRED_KEYS = {
        "assets": [],
        "evidence": [],
        "findings": [],
        "errors": [],
        "metadata": {},
    }

    @classmethod
    def normalize(cls, result: Any) -> Dict[str, Any]:
        if result is None:
            return cls._empty_result()

        if not isinstance(result, dict):
            return {
                "assets": [],
                "evidence": [],
                "findings": [],
                "errors": [
                    f"Invalid module result type: {type(result).__name__}"
                ],
                "metadata": {},
            }

        normalized = {}

        for key, default in cls.REQUIRED_KEYS.items():
            value = result.get(key, default.copy() if isinstance(default, (list, dict)) else default)

            if key in {"assets", "evidence", "findings", "errors"}:
                if value is None:
                    value = []

                if not isinstance(value, list):
                    value = [value]

            elif key == "metadata":
                if value is None:
                    value = {}

                if not isinstance(value, dict):
                    value = {
                        "raw_metadata": value
                    }

            normalized[key] = value

        extra_fields = {
            key: value
            for key, value in result.items()
            if key not in cls.REQUIRED_KEYS
        }

        if extra_fields:
            normalized["metadata"].setdefault(
                "module_data",
                {}
            )
            normalized["metadata"]["module_data"].update(
                extra_fields
            )

        return normalized

    @classmethod
    def normalize_many(
        cls,
        results: List[Any],
    ) -> List[Dict[str, Any]]:
        return [
            cls.normalize(result)
            for result in results
        ]

    @classmethod
    def _empty_result(cls) -> Dict[str, Any]:
        return {
            "assets": [],
            "evidence": [],
            "findings": [],
            "errors": [],
            "metadata": {},
        }