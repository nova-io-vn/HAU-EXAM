package com.aiservice.infrastructure.images;

import java.awt.Color;
import java.awt.RenderingHints;
import java.awt.image.BufferedImage;
import java.io.*;
import javax.imageio.*;
import javax.imageio.stream.ImageOutputStream;

/** Scales pictures to a bounded size and encodes them as PNG (with transparency) or JPEG. */
public final class ImageCodec {
    public static final int MAX_SIDE = 1024;

    private ImageCodec() {
    }

    public record Encoded(byte[] bytes, String mimeType, int width, int height) {
    }

    /** Returns null when the bytes are not an image ImageIO can decode. */
    public static BufferedImage decode(byte[] bytes) {
        try {
            return bytes == null ? null : ImageIO.read(new ByteArrayInputStream(bytes));
        } catch (IOException | RuntimeException e) {
            return null;
        }
    }

    public static Encoded encode(BufferedImage source) throws IOException {
        BufferedImage scaled = scale(source);
        boolean alpha = scaled.getColorModel().hasAlpha();
        return new Encoded(alpha ? png(scaled) : jpeg(scaled), alpha ? "image/png" : "image/jpeg", scaled.getWidth(), scaled.getHeight());
    }

    static BufferedImage scale(BufferedImage source) {
        int w = source.getWidth(), h = source.getHeight();
        double factor = Math.min(1.0, (double) MAX_SIDE / Math.max(w, h));
        boolean alpha = source.getColorModel().hasAlpha();
        int nw = Math.max(1, (int) Math.round(w * factor)), nh = Math.max(1, (int) Math.round(h * factor));
        // Always redraw: this also turns CMYK/indexed images into plain RGB(A) that ImageIO can encode.
        var out = new BufferedImage(nw, nh, alpha ? BufferedImage.TYPE_INT_ARGB : BufferedImage.TYPE_INT_RGB);
        var g = out.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BILINEAR);
        if (!alpha) {
            g.setColor(Color.WHITE);
            g.fillRect(0, 0, nw, nh);
        }
        g.drawImage(source, 0, 0, nw, nh, null);
        g.dispose();
        return out;
    }

    private static byte[] png(BufferedImage image) throws IOException {
        var out = new ByteArrayOutputStream();
        ImageIO.write(image, "png", out);
        return out.toByteArray();
    }

    private static byte[] jpeg(BufferedImage image) throws IOException {
        var out = new ByteArrayOutputStream();
        ImageWriter writer = ImageIO.getImageWritersByFormatName("jpeg").next();
        try (ImageOutputStream ios = ImageIO.createImageOutputStream(out)) {
            writer.setOutput(ios);
            ImageWriteParam param = writer.getDefaultWriteParam();
            param.setCompressionMode(ImageWriteParam.MODE_EXPLICIT);
            param.setCompressionQuality(0.85f);
            writer.write(null, new IIOImage(image, null, null), param);
        } finally {
            writer.dispose();
        }
        return out.toByteArray();
    }
}
