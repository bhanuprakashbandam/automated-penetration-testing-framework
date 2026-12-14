const API_BASE_URL = "http://127.0.0.1:8000";

export async function createAssessment(
    target: string,
    modules: string[]
) {
    const response = await fetch(`${API_BASE_URL}/api/assessments`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            target,
            modules,
        }),
    });

    if (!response.ok) {
        const error = await response.text();
        throw new Error(error || "Failed to create assessment");
    }

    return response.json();
}

export async function runAssessment(
    assessmentId: string,
    target: string,
    module: string = "network_recon"
) {
    const url =
        `${API_BASE_URL}/api/assessments/${assessmentId}/run` +
        `?target=${encodeURIComponent(target)}` +
        `&module=${encodeURIComponent(module)}`;

    const response = await fetch(url, {
        method: "POST",
    });

    if (!response.ok) {
        const error = await response.text();
        throw new Error(error || "Failed to run assessment");
    }

    return response.json();
}

export function getWebSocketUrl(assessmentId: string) {
    return `ws://127.0.0.1:8000/ws/assessments/${assessmentId}`;
}