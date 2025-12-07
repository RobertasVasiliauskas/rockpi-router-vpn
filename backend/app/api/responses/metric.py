metric_400_response = {
	400: {
		"description": "Query parameter error: start/end time validation failed.",
		"content": {
			"application/json": {
				"examples": {
					"StartAfterEnd": {
						"summary": "Start time after end time",
						"value": {"detail": "Query parameter error: start time must be before end time."},
					},
					"EndMissing": {
						"summary": "End time missing",
						"value": {"detail": "Query parameter error: end time is required if start time is provided."},
					},
					"StartMissing": {
						"summary": "Start time missing",
						"value": {"detail": "Query parameter error: start time is required if end time is provided."},
					},
				}
			}
		},
	}
}
