import json
import re
from typing import Optional, Dict, Any, Tuple, List
import httpx
from app.config import settings
from app.schemas import Step, SolutionResult, OCRResponse

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
FALLBACK_GEMINI_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-flash-latest",
]


def _clean_json_text(raw: str) -> str:
    text = raw.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _detect_image_mime(image_base64: str) -> Tuple[str, str]:
    if "," in image_base64 and image_base64.startswith("data:"):
        header, clean_b64 = image_base64.split(",", 1)
        mime_match = re.search(r"data:([^;]+);base64", header)
        mime_type = mime_match.group(1) if mime_match else "image/png"
        return mime_type, clean_b64
    return "image/png", image_base64


def _candidate_models(preferred_model: str) -> List[str]:
    ordered = [preferred_model] + [m for m in FALLBACK_GEMINI_MODELS if m != preferred_model]
    return ordered


class GeminiService:
    @staticmethod
    def resolve_config(
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ) -> Tuple[str, str]:
        key = (api_key or settings.GEMINI_API_KEY or "").strip()
        mdl = (model or settings.GEMINI_MODEL or DEFAULT_GEMINI_MODEL).strip()
        return key, mdl

    @staticmethod
    async def _post_generate_content(
        key: str,
        preferred_model: str,
        payload: Dict[str, Any],
        timeout: float = 25.0,
    ) -> Tuple[Optional[httpx.Response], str]:
        last_resp: Optional[httpx.Response] = None
        async with httpx.AsyncClient(timeout=timeout) as client:
            for mdl in _candidate_models(preferred_model):
                url = f"{GEMINI_API_BASE}/{mdl}:generateContent?key={key}"
                resp = await client.post(url, json=payload)
                last_resp = resp
                if resp.status_code == 200:
                    return resp, mdl
                # Retry next fallback model only on model unavailable / rate limit / high demand
                if resp.status_code not in (404, 429, 503):
                    return resp, mdl
        return last_resp, preferred_model

    @staticmethod
    async def test_connection(
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        key, mdl = GeminiService.resolve_config(api_key, model)
        if not key:
            return {
                "ok": False,
                "model": mdl,
                "message": "No Gemini API key provided.",
            }

        payload = {
            "contents": [{"parts": [{"text": "Reply with exactly: OK"}]}],
            "generationConfig": {"maxOutputTokens": 10, "temperature": 0},
        }
        try:
            resp, active_mdl = await GeminiService._post_generate_content(
                key, mdl, payload, timeout=15.0
            )
            if resp is not None and resp.status_code == 200:
                return {
                    "ok": True,
                    "model": active_mdl,
                    "message": f"Connected to Google Gemini ({active_mdl})!",
                }
            if resp is None:
                return {"ok": False, "model": mdl, "message": "No response from Gemini API"}
            err_json = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {}
            err_msg = err_json.get("error", {}).get("message") or f"HTTP {resp.status_code}"
            return {"ok": False, "model": mdl, "message": err_msg}
        except Exception as exc:
            return {"ok": False, "model": mdl, "message": str(exc)}

    @staticmethod
    async def recognize_math_image(
        image_base64: str,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ) -> Optional[OCRResponse]:
        key, mdl = GeminiService.resolve_config(api_key, model)
        if not key:
            return None

        mime_type, clean_b64 = _detect_image_mime(image_base64)
        prompt = (
            "You are a math OCR engine. Read the mathematical expression, equation, or problem in this image.\n"
            "Return ONLY valid JSON with these keys:\n"
            '{\n'
            '  "latex": "clean mathematical expression or LaTeX (e.g. x^2 - 5x + 6 = 0 or \\\\frac{d}{dx}(x^3))",\n'
            '  "confidence": 0.95,\n'
            '  "detected_type": "quadratic_equation | linear_equation | calculus | trigonometry | arithmetic | word_problem",\n'
            '  "alternatives": ["up to 2 alternative readings if ambiguous, else empty array"]\n'
            "}\n"
            "Do not include markdown code fences."
        )

        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt},
                        {
                            "inline_data": {
                                "mime_type": mime_type,
                                "data": clean_b64,
                            }
                        },
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0.1,
                "maxOutputTokens": 400,
                "responseMimeType": "application/json",
            },
        }

        try:
            resp, active_mdl = await GeminiService._post_generate_content(
                key, mdl, payload, timeout=20.0
            )
            if resp is None or resp.status_code != 200:
                if resp is not None:
                    print(f"Gemini OCR HTTP {resp.status_code}: {resp.text[:300]}")
                return None

            data = resp.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(_clean_json_text(text))
            latex = str(parsed.get("latex", "")).strip()
            if not latex:
                return None

            return OCRResponse(
                latex=latex,
                confidence=float(parsed.get("confidence", 0.96)),
                detected_type=parsed.get("detected_type", "equation"),
                alternatives=parsed.get("alternatives", [])[:3],
                message=f"Recognized via Google Gemini Vision ({active_mdl})",
            )
        except Exception as exc:
            print(f"Gemini OCR error: {exc}")
            return None

    @staticmethod
    async def enhance_solution(
        expression: str,
        sympy_result: SolutionResult,
        mode: str = "detailed",
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ) -> SolutionResult:
        key, mdl = GeminiService.resolve_config(api_key, model)
        if not key:
            return sympy_result

        sympy_solved = sympy_result.subtopic != "unparsed" and "Could not solve" not in sympy_result.quick_answer
        sympy_context = (
            f"Verified SymPy symbolic computation:\n"
            f"- Topic: {sympy_result.topic} / {sympy_result.subtopic}\n"
            f"- Quick Answer: {sympy_result.quick_answer}\n"
            f"- Quick Answer LaTeX: {sympy_result.quick_answer_latex}\n"
            f"- Existing Steps Count: {len(sympy_result.steps)}"
            if sympy_solved
            else "The basic symbolic parser could not parse this directly (it may be a complex expression, inequality, system, word problem, or arithmetic expression). Solve it accurately from first principles."
        )

        detail_instruction = (
            "Provide rich, clear, descriptive step-by-step pedagogical explanations suitable for a student learning the concept (3 to 6 well-structured steps). "
            "Each step must clearly explain WHAT transformation is done and WHY we take this step in plain, encouraging language, plus a relevant common_mistake_warning and a practical tip where helpful."
            if mode != "quick"
            else "Provide concise yet clear mathematical steps (2 to 4 steps) leading cleanly to the final answer."
        )

        prompt = (
            "You are an expert mathematics tutor powering a Final Year Project called MathSolver.\n"
            f"Student's input expression/problem: {expression}\n\n"
            f"{sympy_context}\n\n"
            f"{detail_instruction}\n\n"
            "IMPORTANT RULES:\n"
            "1. Use valid KaTeX-compatible LaTeX in latex_formatted, quick_answer_latex, latex_before, and latex_after (do NOT wrap LaTeX strings in $ or $$).\n"
            "2. If SymPy already provided a verified exact answer above, keep your final mathematical answer consistent with SymPy.\n"
            "3. Even for simple numbers or arithmetic (e.g. '10' or '2 + 3 * 4'), explain its mathematical properties or order-of-operations clearly instead of generic token-parsing filler.\n"
            "4. Return ONLY valid JSON matching this exact structure:\n"
            "{\n"
            '  "topic": "algebra | calculus | trigonometry | arithmetic | geometry | statistics",\n'
            '  "subtopic": "snake_case_subtopic",\n'
            '  "latex_formatted": "clean KaTeX LaTeX of the input",\n'
            '  "quick_answer": "plain text final answer",\n'
            '  "quick_answer_latex": "KaTeX LaTeX final answer",\n'
            '  "summary_explanation": "2-3 sentence descriptive summary explaining the concept, method used, and final result",\n'
            '  "steps": [\n'
            "    {\n"
            '      "step_number": 1,\n'
            '      "title": "Descriptive Step Title",\n'
            '      "math_operation": "Short label of operation applied",\n'
            '      "latex_before": "optional LaTeX before this step or null",\n'
            '      "latex_after": "KaTeX LaTeX showing the expression/equation after this step",\n'
            '      "rule_name": "Theorem / Mathematical Rule Name",\n'
            '      "explanation": "Detailed, student-friendly explanation of WHY we take this step and how the math works.",\n'
            '      "common_mistake_warning": "Specific mistake students commonly make on this step, or null",\n'
            '      "tip": "Helpful Teacher Tip or intuition, or null"\n'
            "    }\n"
            "  ]\n"
            "}"
        )

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": 2500,
                "responseMimeType": "application/json",
            },
        }

        try:
            resp, _active_mdl = await GeminiService._post_generate_content(
                key, mdl, payload, timeout=25.0
            )
            if resp is None or resp.status_code != 200:
                if resp is not None:
                    print(f"Gemini solve HTTP {resp.status_code}: {resp.text[:300]}")
                return sympy_result

            data = resp.json()
            raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(_clean_json_text(raw_text))

            raw_steps = parsed.get("steps") or []
            if not raw_steps:
                return sympy_result

            steps = []
            for idx, st in enumerate(raw_steps, start=1):
                steps.append(
                    Step(
                        step_number=int(st.get("step_number") or idx),
                        title=str(st.get("title") or f"Step {idx}"),
                        math_operation=str(st.get("math_operation") or "Transform expression"),
                        latex_before=st.get("latex_before"),
                        latex_after=str(st.get("latex_after") or sympy_result.latex_formatted),
                        rule_name=str(st.get("rule_name") or "Mathematical Principle"),
                        explanation=str(st.get("explanation") or ""),
                        common_mistake_warning=st.get("common_mistake_warning"),
                        tip=st.get("tip"),
                    )
                )

            return SolutionResult(
                topic=str(parsed.get("topic") or sympy_result.topic),
                subtopic=str(parsed.get("subtopic") or sympy_result.subtopic),
                original_expression=expression,
                latex_formatted=str(parsed.get("latex_formatted") or sympy_result.latex_formatted),
                quick_answer=sympy_result.quick_answer if sympy_solved else str(parsed.get("quick_answer") or sympy_result.quick_answer),
                quick_answer_latex=sympy_result.quick_answer_latex if sympy_solved else str(parsed.get("quick_answer_latex") or sympy_result.quick_answer_latex),
                summary_explanation=str(parsed.get("summary_explanation") or sympy_result.summary_explanation),
                steps=steps,
                graph_data=sympy_result.graph_data,
                similar_problems_available=True,
                variables=sympy_result.variables,
                solver_engine="gemini_hybrid" if sympy_solved else "gemini_ai",
                ai_enhanced=True,
            )
        except Exception as exc:
            print(f"Gemini enhance_solution error: {exc}")
            return sympy_result


gemini_service = GeminiService()
