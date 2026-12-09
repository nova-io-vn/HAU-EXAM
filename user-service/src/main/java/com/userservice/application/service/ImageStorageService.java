package com.userservice.application.service;

import com.userservice.application.exception.ImageUploadException;
import com.userservice.application.model.ImageUploadCommand;
import com.userservice.application.model.StoredImage;
import com.userservice.application.port.out.ImageStoragePort;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.util.Locale;
import java.util.Set;

@Service
public class ImageStorageService {
    private static final Set<String> ALLOWED_TYPES = Set.of("image/jpeg", "image/png", "image/webp", "image/gif");
    private final ImageStoragePort storage;
    private final long maxSize;

    public ImageStorageService(ImageStoragePort storage, @Value("${cloudinary.image-max-size-bytes:5242880}") long maxSize) {
        this.storage = storage; this.maxSize = maxSize;
    }

    public StoredImage upload(ImageUploadCommand command, String folder) {
        if (command == null || command.bytes() == null || command.bytes().length == 0) throw new ImageUploadException("Image file is empty");
        if (command.size() > maxSize || command.bytes().length > maxSize) throw new ImageUploadException("Image file is too large");
        String type = command.contentType() == null ? "" : command.contentType().toLowerCase(Locale.ROOT);
        if (!ALLOWED_TYPES.contains(type)) throw new ImageUploadException("Unsupported image type");
        // The declared type comes from the client; the file header must agree (blocks SVG/HTML/PDF renamed as images).
        if (!signatureMatches(command.bytes(), type)) throw new ImageUploadException("Image content does not match its type");
        return storage.upload(command, folder);
    }

    static boolean signatureMatches(byte[] b, String type) {
        return switch (type) {
            case "image/png" -> b.length > 8 && (b[0] & 0xFF) == 0x89 && b[1] == 'P' && b[2] == 'N' && b[3] == 'G';
            case "image/jpeg" -> b.length > 3 && (b[0] & 0xFF) == 0xFF && (b[1] & 0xFF) == 0xD8 && (b[2] & 0xFF) == 0xFF;
            case "image/webp" -> b.length > 12 && b[0] == 'R' && b[1] == 'I' && b[2] == 'F' && b[3] == 'F'
                    && b[8] == 'W' && b[9] == 'E' && b[10] == 'B' && b[11] == 'P';
            case "image/gif" -> b.length > 6 && b[0] == 'G' && b[1] == 'I' && b[2] == 'F' && b[3] == '8';
            default -> false;
        };
    }
}
