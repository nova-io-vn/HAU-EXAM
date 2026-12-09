package com.notificationservice.application.dto;

/** Whether a user wants notifications delivered outside the app, per channel. */
public record ChannelPreferences(boolean email, boolean telegram) {
    public static final ChannelPreferences DEFAULT = new ChannelPreferences(true, true);
}
