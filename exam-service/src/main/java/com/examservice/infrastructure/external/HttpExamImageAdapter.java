package com.examservice.infrastructure.external;

import com.examservice.application.port.out.ExamImagePort;
import com.examservice.domain.exception.UpstreamServiceException;
import java.io.IOException;
import java.io.InputStream;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.Arrays;
import java.util.Locale;
import java.util.Set;
import java.util.stream.Collectors;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/**
 * Fetches exam images over HTTPS from an allow-list of hosts only (no redirects, size and time limits),
 * so a stored imageUrl cannot be used to make the service call arbitrary internal addresses.
 * Cloudinary images are requested as JPEG/PNG because PDFBox cannot decode WebP.
 */
@Component
public class HttpExamImageAdapter implements ExamImagePort {
    private static final String CLOUDINARY_HOST = "res.cloudinary.com";
    private static final String CLOUDINARY_UPLOAD = "/image/upload/";
    private final HttpClient client;
    private final Set<String> allowedHosts;
    private final long maxBytes;
    private final Duration timeout;

    public HttpExamImageAdapter(@Value("${exam.pdf.image-hosts:res.cloudinary.com}") String allowedHosts,
                                @Value("${exam.pdf.image-max-bytes:10485760}") long maxBytes,
                                @Value("${exam.pdf.image-timeout-seconds:15}") long timeoutSeconds) {
        this.allowedHosts = Arrays.stream(allowedHosts.split(","))
                .map(host -> host.trim().toLowerCase(Locale.ROOT)).filter(host -> !host.isEmpty())
                .collect(Collectors.toUnmodifiableSet());
        this.maxBytes = maxBytes;
        this.timeout = Duration.ofSeconds(timeoutSeconds);
        this.client = HttpClient.newBuilder().followRedirects(HttpClient.Redirect.NEVER)
                .connectTimeout(Duration.ofSeconds(5)).build();
    }

    @Override
    public byte[] fetch(String url) {
        URI uri = printableUri(validate(url));
        HttpRequest request = HttpRequest.newBuilder(uri).timeout(timeout).header("Accept", "image/jpeg,image/png").GET().build();
        try {
            HttpResponse<InputStream> response = client.send(request, HttpResponse.BodyHandlers.ofInputStream());
            try (InputStream body = response.body()) {
                if (response.statusCode() != 200) throw new UpstreamServiceException("Image host answered " + response.statusCode());
                String type = response.headers().firstValue("Content-Type").orElse("");
                if (!type.toLowerCase(Locale.ROOT).startsWith("image/")) throw new UpstreamServiceException("Image host returned non-image content");
                byte[] bytes = body.readNBytes((int) Math.min(Integer.MAX_VALUE - 8, maxBytes + 1));
                if (bytes.length > maxBytes) throw new UpstreamServiceException("Image is too large");
                if (bytes.length == 0) throw new UpstreamServiceException("Image is empty");
                return bytes;
            }
        } catch (InterruptedException exception) {
            Thread.currentThread().interrupt();
            throw new UpstreamServiceException("Image download interrupted");
        } catch (IOException exception) {
            throw new UpstreamServiceException("Image download failed");
        }
    }

    private URI validate(String url) {
        URI uri;
        try {
            uri = URI.create(url == null ? "" : url.trim());
        } catch (IllegalArgumentException exception) {
            throw new IllegalArgumentException("Image URL is invalid");
        }
        String host = uri.getHost() == null ? "" : uri.getHost().toLowerCase(Locale.ROOT);
        boolean defaultPort = uri.getPort() == -1 || uri.getPort() == 443;
        if (!"https".equalsIgnoreCase(uri.getScheme()) || uri.getUserInfo() != null || !defaultPort
                || !allowedHosts.contains(host))
            throw new IllegalArgumentException("Image URL is not on an allowed image host");
        return uri;
    }

    /** Asks Cloudinary for a JPEG (PNG for PNG sources) no wider than 1600px. */
    static URI printableUri(URI uri) {
        String path = uri.getRawPath();
        int index = path == null ? -1 : path.indexOf(CLOUDINARY_UPLOAD);
        if (!CLOUDINARY_HOST.equalsIgnoreCase(uri.getHost()) || index < 0) return uri;
        String format = path.toLowerCase(Locale.ROOT).endsWith(".png") ? "f_png" : "f_jpg,q_90";
        String transformed = path.substring(0, index + CLOUDINARY_UPLOAD.length()) + format + ",c_limit,w_1600/"
                + path.substring(index + CLOUDINARY_UPLOAD.length());
        return URI.create("https://" + uri.getRawAuthority() + transformed);
    }
}
