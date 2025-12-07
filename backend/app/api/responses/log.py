log_400_response = {
    400: {
        "description": "Bad Request: Log file path or parameters are invalid.",
        "content": {
            "application/json": {
                "examples": {
                    "InvalidPath": {
                        "summary": "Invalid log file path",
                        "value": {
                            "detail": "Log file path is invalid or unsupported."
                        },
                    },
                    "MissingQueryParams": {
                        "summary": "Missing required query parameter",
                        "value": {
                            "detail": "Query parameter 'lines' is required and must be an integer."
                        },
                    },
                }
            }
        },
    }
}

log_404_response = {
    404: {
        "description": "Log file not found on the server.",
        "content": {
            "application/json": {
                "example": {
                    "detail": "Log file not found"
                }
            }
        }
    }
}

log_500_response = {
    500: {
        "description": "Internal Server Error: Failed to read logs.",
        "content": {
            "application/json": {
                "examples": {
                    "FileReadError": {
                        "summary": "Error reading log file",
                        "value": {
                            "detail": "An unexpected error occurred while reading the log file."
                        }
                    },
                    "PermissionError": {
                        "summary": "Permission denied",
                        "value": {
                            "detail": "The application does not have permission to access the log file."
                        }
                    }
                }
            }
        }
    }
}
