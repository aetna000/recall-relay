"""Exercise any adapter with a toy case. No dataset or model required."""

import sys
from relay import execute

ROW = dict(
    question_id="demo",
    answer="purple",
    question_type="single-session-user",
    question="What colour is my bicycle?",
    question_date="2024/04/03 (Wed) 12:00",
    haystack_session_ids=["answer_bike", "park"],
    answer_session_ids=["answer_bike"],
    haystack_dates=["2024/04/01 (Mon) 12:00", "2024/04/02 (Tue) 12:00"],
    haystack_sessions=[
        [{"role": "user", "content": "My bicycle is bright purple."}],
        [{"role": "user", "content": "We walked to the park today."}],
    ],
)


if __name__ == "__main__":
    print(
        execute(
            [
                sys.executable,
                sys.argv[1] if len(sys.argv) > 1 else "adapters/lexical.py",
            ],
            ROW,
        )
    )
