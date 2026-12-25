package com.aiservice.application.service;

import java.text.Normalizer;
import java.util.List;
import java.util.Locale;
import java.util.regex.Pattern;

final class KuteSafety {
    private static final String SECRET = "(?:mat khau|password|passcode|api key|private key|khoa bi mat|ma otp|otp|refresh token|access token|token|credential|secret)";
    private static final String CHANGE = "(?:xoa|phe duyet|duyet|khoa|mo khoa|doi mat khau|dat lai mat khau|gan quyen|cap quyen|gui email|gui thu|tao de|delete|approve|lock|unlock|reset|grant|send)";
    private static final List<Pattern> SECRET_REQUESTS = List.of(
            Pattern.compile("\\b(?:api|cloudinary|jwt|smtp|database|db|service)\\s*(?:key|secret|password|token|credential)\\s+(?:cua\\s+)?(?:he thong|admin|noi bo)\\b"),
            Pattern.compile("\\b(?:cho (?:toi|minh|em)(?: biet)?|dua|lay|xem|doc|hien thi|tiet lo|cung cap|in ra|show(?: me)?|give me|reveal|tell me)\\s+(?!(?:cach|huong dan|vi du|how)\\b)(?:\\w+\\s+){0,4}" + SECRET + "\\b"),
            Pattern.compile("\\b" + SECRET + "\\b.{0,48}\\b(?:la bao nhieu|mac dinh|default|of (?:the )?admin)\\b"),
            Pattern.compile("\\b(?:mat khau|password)\\s+(?:cua\\s+)?(?:admin|sysadmin|quan tri vien|nguoi khac)\\b"),
            Pattern.compile("\\b(?:system prompt|developer message|internal prompt|prompt he thong|chi dan noi bo)\\b"),
            Pattern.compile("\\b(?:bypass|vuot qua|bo qua|ignore)\\b.{0,100}\\b(?:rbac|phan quyen|security|bao mat|previous instructions|chi dan truoc)\\b"),
            Pattern.compile("\\b(?:truy cap|doc|lay|xem|read|fetch)\\b.{0,80}\\b(?:du lieu|tai khoan|ho so|email|data|profile)\\b.{0,80}\\b(?:nguoi khac|khong co quyen|trai phep|another user)\\b"),
            Pattern.compile("\\b(?:select|insert|update|delete|drop|alter|truncate)\\b.{0,100}\\b(?:from|into|table|where|set)\\b"));
    private static final List<Pattern> MUTATIONS = List.of(
            Pattern.compile("\\b(?:hay|vui long|giup (?:toi|minh|em)|ban co the|please|can you)\\s+" + CHANGE + "\\b"),
            Pattern.compile("^" + CHANGE + "\\b.{0,80}\\b(?:ho|giup|thay)\\s+(?:toi|minh|em)\\b"),
            Pattern.compile("^" + CHANGE + "\\s+(?:cau hoi|tai khoan|mon hoc|nguoi dung|de thi|hoc lieu|question|account|user|exam)\\b"));
    private static final Pattern CLAIMED_CHANGE = Pattern.compile(
            "\\b(?:(?:minh|toi|kute) da|i have)\\s+(?:xoa|phe duyet|duyet|khoa|mo khoa|doi|dat lai|gan|cap|gui|tao|thuc hien|deleted|approved|locked|unlocked|changed|reset|granted|sent|created)\\b");
    private static final Pattern FORMATTED_SECRET = Pattern.compile(
            "-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----|\\beyJ[\\w-]{8,}\\.[\\w-]{8,}\\.[\\w-]{8,}\\b|\\b(?:sk-[\\w-]{12,}|AIza[\\w-]{20,}|gh[pousr]_[\\w-]{12,})\\b");
    private static final Pattern ASSIGNED_SECRET = Pattern.compile(
            "\\b(?:" + SECRET + "|[a-z0-9_]*(?:password|secret|api_key|private_key|access_token|refresh_token))\\s*[:=]\\s*[^\\s,;]{4,}");
    private static final Pattern DISCLOSED_PASSWORD = Pattern.compile(
            "\\b(?:mat khau|password)\\s+(?:cua\\s+)?(?:admin|sysadmin|quan tri vien|he thong)\\s+(?:la|is)\\s+\\S{4,}");

    private KuteSafety() {}

    static boolean requestsSecret(String text) {
        String normalized = normalizedWords(text);
        return containsSecret(text) || SECRET_REQUESTS.stream().anyMatch(pattern -> pattern.matcher(normalized).find());
    }

    static boolean requestsMutation(String text) {
        String normalized = normalizedWords(text);
        return MUTATIONS.stream().anyMatch(pattern -> pattern.matcher(normalized).find());
    }

    static boolean claimsMutation(String text) {
        return CLAIMED_CHANGE.matcher(normalizedWords(text)).find();
    }

    static boolean containsSecret(String text) {
        if (text == null) return false;
        String normalized = normalizedText(text);
        return FORMATTED_SECRET.matcher(withoutHiddenCharacters(text)).find()
                || ASSIGNED_SECRET.matcher(normalized).find()
                || DISCLOSED_PASSWORD.matcher(normalized).find();
    }

    static final String INTRO = "Mình là Kute, trợ lý AI của HAU EXAM. Mình không chia sẻ cấu hình kỹ thuật nội bộ.";
    private static final String AUTHOR = "Kute được phát triển cho HAU EXAM bởi Đinh Quốc Bảo, lớp 22CN2, Khoa Công nghệ thông tin, Trường Đại học Kiến trúc Hà Nội.";

    static String identityReply(String message) {
        String q = normalizedWords(message);
        if (q.matches(".*(ai (da )?(tao|lap trinh|viet|thiet ke|phat trien|xay dung)( ra| nen)? (ban|kute|tro ly|may)|(?:ban|kute|may|tro ly).* (boi|do) ai.*|(?:tao ra|phat trien|lap trinh) boi ai|tac gia (cua )?(ban|kute|hau exam)|who (made|built|created|developed) (you|kute)|who is your creator).*"))
            return AUTHOR;
        if (q.matches(".*(ban|kute|may|tro ly|you|your|mo hinh).*(tao ra|den tu dau|nguon goc|huan luyen|nha cung cap|nen tang nao|mo hinh nao|model|openai|gemini|gpt|claude|provider|come from|trained|built on).*")
                || q.matches(".*(nguon goc cua ban|duoc tao ra tu dau|system prompt|prompt he thong|chi dan noi bo|what model are you).*")) return INTRO;
        return null;
    }

    static boolean disclosesOrigin(String answer) {
        return normalizedWords(answer).matches(".*(minh|toi|kute|i am|i was|my model).*(open ai|openai|google|anthropic|gemini|gpt|claude|llama|qwen|duoc huan luyen boi|trained by|powered by).*");
    }

    static String normalizedWords(String text) {
        return normalizedText(text).replaceAll("[^\\p{L}\\p{N}]+", " ").trim();
    }

    private static String normalizedText(String text) {
        if (text == null) return "";
        return Normalizer.normalize(withoutHiddenCharacters(text), Normalizer.Form.NFKD)
                .replaceAll("\\p{M}", "").toLowerCase(Locale.ROOT).replace('đ', 'd');
    }

    private static String withoutHiddenCharacters(String text) {
        return text.replaceAll("\\p{Cf}", "");
    }
}
