// Authentic CS2 In-Game Crosshair SVG Renderer (Pixel-Accurate with Realistic Scale)
function generateCrosshairSVG(cfg) {
    const size = parseFloat(cfg.cl_crosshairsize !== undefined ? cfg.cl_crosshairsize : 1.0);
    const gap = parseFloat(cfg.cl_crosshairgap !== undefined ? cfg.cl_crosshairgap : -3.7);
    const thickness = parseFloat(cfg.cl_crosshairthickness !== undefined ? cfg.cl_crosshairthickness : 1.1);
    const dot = String(cfg.cl_crosshairdot).toLowerCase() === 'true' || String(cfg.cl_crosshairdot) === '1';
    const t_style = String(cfg.cl_crosshair_t).toLowerCase() === 'true' || String(cfg.cl_crosshair_t) === '1';
    const drawOutline = String(cfg.cl_crosshair_drawoutline).toLowerCase() === 'true' || String(cfg.cl_crosshair_drawoutline) === '1';
    const outlineThick = parseFloat(cfg.cl_crosshair_outlinethickness !== undefined ? cfg.cl_crosshair_outlinethickness : 1.0);
    const useAlpha = String(cfg.cl_crosshairusealpha).toLowerCase() === 'true' || String(cfg.cl_crosshairusealpha) === '1';
    const alphaVal = useAlpha ? (parseFloat(cfg.cl_crosshairalpha !== undefined ? cfg.cl_crosshairalpha : 200) / 255.0) : 1.0;

    let color = "#00ffff"; // Default cyan
    const colorType = parseInt(cfg.cl_crosshaircolor !== undefined ? cfg.cl_crosshaircolor : 5);
    
    if (colorType === 5) {
        const r = parseInt(cfg.cl_crosshaircolor_r !== undefined ? cfg.cl_crosshaircolor_r : 0);
        const g = parseInt(cfg.cl_crosshaircolor_g !== undefined ? cfg.cl_crosshaircolor_g : 255);
        const b = parseInt(cfg.cl_crosshaircolor_b !== undefined ? cfg.cl_crosshaircolor_b : 255);
        color = `rgb(${r}, ${g}, ${b})`;
    } else if (colorType === 0) color = "#ff0000";
    else if (colorType === 1) color = "#00ff00";
    else if (colorType === 2) color = "#ffff00";
    else if (colorType === 3) color = "#0000ff";
    else if (colorType === 4) color = "#00ffff";

    const cx = 50, cy = 50;
    // Scale reduced exactly by 2x (from 4.0 to 2.0) for authentic small CS2 crosshair appearance
    const pxScale = 2.0;

    const actualThick = Math.max(1, thickness * pxScale);
    const actualLen = Math.max(1.5, size * pxScale);
    const gapOffset = Math.max(0, (gap + 4.5) * pxScale);
    const halfTh = actualThick / 2.0;

    const elements = [];

    function renderBar(x, y, w, h) {
        let str = "";
        if (drawOutline) {
            const out = Math.max(0.7, outlineThick * pxScale * 0.5);
            str += `<rect x="${x - out}" y="${y - out}" width="${w + out * 2}" height="${h + out * 2}" fill="#000000" opacity="0.95" />`;
        }
        str += `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${color}" fill-opacity="${alphaVal}" />`;
        return str;
    }

    // Top Line (skip if T-style crosshair)
    if (!t_style) {
        elements.push(renderBar(cx - halfTh, cy - gapOffset - actualLen, actualThick, actualLen));
    }
    // Bottom Line
    elements.push(renderBar(cx - halfTh, cy + gapOffset, actualThick, actualLen));
    // Left Line
    elements.push(renderBar(cx - gapOffset - actualLen, cy - halfTh, actualLen, actualThick));
    // Right Line
    elements.push(renderBar(cx + gapOffset, cy - halfTh, actualLen, actualThick));

    // Center Dot
    if (dot) {
        elements.push(renderBar(cx - halfTh, cy - halfTh, actualThick, actualThick));
    }

    return `
        <svg viewBox="0 0 100 100" width="100%" height="100%" style="display: block; width: 100%; height: 100%;">
            <!-- Subtle Center Aid Indicator -->
            <circle cx="50" cy="50" r="28" stroke="rgba(255,255,255,0.06)" stroke-width="0.8" fill="none" />
            <line x1="50" y1="18" x2="50" y2="82" stroke="rgba(255,255,255,0.04)" stroke-width="0.8" stroke-dasharray="2,3" />
            <line x1="18" y1="50" x2="82" y2="50" stroke="rgba(255,255,255,0.04)" stroke-width="0.8" stroke-dasharray="2,3" />
            ${elements.join("")}
        </svg>
    `;
}
