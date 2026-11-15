"""Entry point for asynchronous document processing workers."""


def main() -> None:
    # The durable job queue is selected as part of the first ingestion milestone.
    # Keeping this process separate lets uploads return before extraction/indexing.
    print("AI Drive Assistant worker is ready; no jobs are configured yet.")


if __name__ == "__main__":
    main()
