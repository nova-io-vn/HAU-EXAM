package com.notificationservice.infrastructure.persistence.adapter;

import com.notificationservice.application.dto.ChannelPreferences;
import com.notificationservice.application.port.out.ChannelPreferenceStore;
import com.notificationservice.infrastructure.persistence.entity.ChannelPreferenceEntity;
import com.notificationservice.infrastructure.persistence.repository.JpaChannelPreferenceRepository;
import org.springframework.stereotype.Component;

import java.time.Clock;
import java.time.Instant;
import java.util.UUID;

@Component
public class ChannelPreferencePersistenceAdapter implements ChannelPreferenceStore {
    private final JpaChannelPreferenceRepository repository;
    private final Clock clock;

    public ChannelPreferencePersistenceAdapter(JpaChannelPreferenceRepository repository, Clock clock) {
        this.repository = repository;
        this.clock = clock;
    }

    @Override
    public ChannelPreferences get(UUID userId) {
        return repository.findById(userId)
                .map(e -> new ChannelPreferences(e.isEmailEnabled(), e.isTelegramEnabled()))
                .orElse(ChannelPreferences.DEFAULT);
    }

    @Override
    public void save(UUID userId, ChannelPreferences preferences) {
        ChannelPreferenceEntity entity = repository.findById(userId).orElseGet(() -> {
            ChannelPreferenceEntity created = new ChannelPreferenceEntity();
            created.setUserId(userId);
            return created;
        });
        entity.setEmailEnabled(preferences.email());
        entity.setTelegramEnabled(preferences.telegram());
        entity.setUpdatedAt(Instant.now(clock));
        repository.save(entity);
    }
}
