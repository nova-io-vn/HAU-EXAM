package com.notificationservice.infrastructure.persistence.repository;

import com.notificationservice.infrastructure.persistence.entity.ChannelPreferenceEntity;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.UUID;

public interface JpaChannelPreferenceRepository extends JpaRepository<ChannelPreferenceEntity, UUID> { }
