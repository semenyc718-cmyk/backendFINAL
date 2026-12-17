export const API_URL = "";

export async function getResponseData(response) {
    const text = await response.text();

    let data;

    try {
        data = text ? JSON.parse(text) : {};
    } catch {
        throw new Error("Сервер вернул некорректный ответ.");
    }

    // Обработка ошибок сервера
    if (!response.ok) {
        let detail = data?.detail;

        // Обработка ошибок валидации Pydantic
        if (Array.isArray(detail)) {
            detail = detail
                .map(item => item.msg)
                .join("; ");
        }

        throw new Error(
            detail || `Ошибка сервера (HTTP ${response.status}).`
        );
    }

    return data;
}