-- Per-user switches for the delivery channels outside the app.
-- In-app and realtime notifications are always kept; OTP and account approval emails are always sent.
CREATE TABLE notification_channel_preferences (
    user_id          UUID PRIMARY KEY,
    email_enabled    BOOLEAN                  NOT NULL DEFAULT TRUE,
    telegram_enabled BOOLEAN                  NOT NULL DEFAULT TRUE,
    updated_at       TIMESTAMP WITH TIME ZONE NOT NULL
);

-- Telegram notification types for lecturers (USER role).
ALTER TABLE telegram_preferences ADD COLUMN assignments BOOLEAN NOT NULL DEFAULT TRUE;
ALTER TABLE telegram_preferences ADD COLUMN review_results BOOLEAN NOT NULL DEFAULT TRUE;
ALTER TABLE telegram_preferences ADD COLUMN ai_results BOOLEAN NOT NULL DEFAULT TRUE;
