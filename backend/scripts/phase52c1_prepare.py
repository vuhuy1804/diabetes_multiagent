"""Build versioned candidate from preserved v1; no DB or environment access."""
import json
from pathlib import Path


def prepare():
    folder = Path(__file__).resolve().parents[2] / 'data/knowledge/candidates'
    data = json.loads((folder / 'phase52_enhancement.json').read_text(encoding='utf-8'))
    data.update(version='phase52-candidate-v2-c1', supersedes='phase52_enhancement.json')
    for fact in data['facts']:
        meta, fid = fact['knowledge'], fact['id']
        if fid in ('f52-screen-uspstf', 'f52-screen-interval'):
            del meta['conditions']['bmi_min']
            meta['conditions']['uspstf_bmi_scope'] = True
            meta['exceptions'] = 'Consider earlier screening in high-prevalence groups and lower BMI for Asian Americans; no ethnicity inference. Packet models ages 35–70; exclusion is not advice against testing.'
            fact['text'] += ' USPSTF còn cân nhắc BMI thấp hơn cho người Mỹ gốc Á và tuổi sớm hơn ở nhóm có tỷ lệ bệnh cao; không tự suy quần thể của cá nhân.'
        if fid == 'f52-lab-rpg':
            meta['conditions'] = {'pregnant': False, 'classic_symptoms_or_crisis': True}
            meta['limitations'] = 'Any symptom does not establish classic hyperglycemia symptoms; missing classic/crisis status remains UNKNOWN. No automatic crisis inference.'
        if fid == 'f52-risk-bmi':
            meta['conditions']['age_min'] = 20
            meta['limitations'] = 'Conservative adult BMI packet starts at 20: source directs ages 2–19 to child/teen BMI interpretation. Cutoffs are source-specific.'
        if fid == 'f52-lab-a1c':
            fact['text'] = fact['text'].replace('hỗ trợ chẩn đoán type 2', 'là mốc xét nghiệm hỗ trợ chẩn đoán đái tháo đường').replace('cần chuẩn NGSP/DCCT', 'cần xét nghiệm phòng lab chuẩn NGSP/DCCT')
            fact['text'] += ' Riêng ngưỡng này không xác định type bệnh.'
        if fid == 'f52-lab-ogtt':
            fact['text'] = fact['text'].replace('75 g glucose', '75 g glucose khan hòa trong nước')
            meta['limitations'] = 'Not a complete preparation protocol; follow laboratory instructions, including pre-test diet.'
        if fid in ('f52-lab-fpg', 'f52-lab-ogtt', 'f52-lab-rpg'):
            meta['limitations'] = meta.get('limitations', '') + ' Threshold alone does not identify diabetes type or diagnose an individual.'
    data['source_verifications']['p52-niddk-lab']['version'] = 'Public clinical tool; update date NOT STATED; references ADA2020, not ADA2027'
    for review in data['source_verifications'].values():
        review.update(review_phase='5.2C.1', access='Official full page sections re-read via web, 2026-12-24; not clinical expert validation')
    return data


if __name__ == '__main__':
    path = Path(__file__).resolve().parents[2] / 'data/knowledge/candidates/phase52_enhancement_v2_c1.json'
    # Explicit deterministic development builder; historical v1 is never written.
    path.write_text(json.dumps(prepare(), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
