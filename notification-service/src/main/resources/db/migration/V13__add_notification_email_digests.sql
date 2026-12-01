CREATE TABLE notification_email_digests (
    user_id UUID NOT NULL,
    digest_date DATE NOT NULL,
    PRIMARY KEY (user_id, digest_date)
);

CREATE INDEX idx_notifications_unread_created ON notifications (is_read, created_at);
