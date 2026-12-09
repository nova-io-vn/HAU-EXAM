package com.notificationservice.application.port.out;

import com.notificationservice.application.dto.ChannelPreferences;

import java.util.UUID;

public interface ChannelPreferenceStore {
    /** The saved choice, or {@link ChannelPreferences#DEFAULT} when the user never changed it. */
    ChannelPreferences get(UUID userId);

    void save(UUID userId, ChannelPreferences preferences);
}
