package com.examservice.infrastructure.rabbitmq;

import org.springframework.amqp.core.TopicExchange;
import org.springframework.amqp.support.converter.JacksonJsonMessageConverter;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class ExamRabbitConfiguration {
    public static final String EXCHANGE = "exam.exchange";

    @Bean
    TopicExchange examExchange() {
        return new TopicExchange(EXCHANGE, true, false);
    }

    @Bean
    JacksonJsonMessageConverter examMessageConverter() {
        return new JacksonJsonMessageConverter();
    }
}
