from pyautocad import Autocad, APoint
import math

acad = Autocad(create_if_not_exists=True)
print("🚀 [S형 완화곡선 초정밀 계산 엔진]")

def calc_precise_f(L, R):
    if L <= 0:
        return 0
    return (L**2)/(24.0*R) - (L**4)/(2688.0*R**3) + (L**6)/(506880.0*R**5)

def run_s_curve_final_verified():
    try:
        print("첫 번째 원곡선(R1)을 선택하세요.")
        arc1 = acad.get_selection()[0]
        print("두 번째 원곡선(R2)을 선택하세요.")
        arc2 = acad.get_selection()[0]
    except Exception:
        print("❌ 원곡선을 순서대로 선택해주세요."); return

    if not hasattr(arc1, 'Radius') or not hasattr(arc2, 'Radius'):
        print("❌ 선택한 객체가 호(Arc)가 아닙니다. Arc를 선택해주세요.")
        return

    R1, R2 = float(arc1.Radius), float(arc2.Radius)
    cp1, cp2 = arc1.Center, arc2.Center

    # 도면상 측정된 총 이격량 (Σf)
    # S형 완화곡선: 각 원곡선이 외측(접선 방향)으로 이정 → D = (R1+R2) - Σf
    D = math.sqrt((cp2[0]-cp1[0])**2 + (cp2[1]-cp1[1])**2)
    f_total_measured = (R1 + R2) - D

    if f_total_measured <= 0:
        print("❌ 두 원의 중심 간격이 R1+R2보다 큽니다. S형 완화곡선 배치가 맞는지 확인하세요.")
        return

    # L1 = L2 공통 L값 역산 (수렴 반복)
    # S형 공통 L 유도: L = sqrt( 24 * Σf * R_eff ),  R_eff = (R1*R2)/(R1+R2)
    R_eff = (R1 * R2) / (R1 + R2)
    curr_f_total = f_total_measured
    TOLERANCE = 1e-12
    for _ in range(100):
        L_common = math.sqrt(24.0 * curr_f_total * R_eff)
        f_check = calc_precise_f(L_common, R1) + calc_precise_f(L_common, R2)
        delta = f_total_measured - f_check
        curr_f_total += delta
        if abs(delta) < TOLERANCE:
            break

    # A값 도출 (A = sqrt(R * L))
    raw_A1 = math.sqrt(R1 * L_common)
    raw_A2 = math.sqrt(R2 * L_common)

    # 1단위 정수화
    final_A1 = float(round(raw_A1))
    final_A2 = float(round(raw_A2))

    # 정수 A 기반 제원 및 이정량 재산출
    final_L1 = (final_A1**2) / R1
    final_L2 = (final_A2**2) / R2
    final_f1 = calc_precise_f(final_L1, R1)
    final_f2 = calc_precise_f(final_L2, R2)
    final_f_total = final_f1 + final_f2

    # CAD 보정 이동 (원본 arc2는 도면에 유지, 보정된 복사본을 빨간색으로 생성)
    correction_dist = final_f_total - f_total_measured
    angle_vec = math.atan2(cp2[1]-cp1[1], cp2[0]-cp1[0])

    new_arc2 = arc2.Copy()
    new_arc2.Move(APoint(0, 0), APoint(math.cos(angle_vec)*correction_dist, math.sin(angle_vec)*correction_dist))
    new_arc2.Color = 1
    new_arc2.Update()

    # 결과 출력
    print(f"\n" + "═"*70)
    print(f"  [S형 완화곡선 초정밀 검토 결과]")
    print(f"─"*70)
    print(f"  1. 설계 목표 L (L1=L2 일치)  : {L_common:15.12f} m")
    print(f"  2. 역산된 원본 A1 (R={R1:0.0f}) : {raw_A1:15.12f}")
    print(f"  3. 역산된 원본 A2 (R={R2:0.0f}) : {raw_A2:15.12f}")
    print(f"─"*70)
    print(f"  [정수화 보정 결과]")
    print(f"   - 확정 A1: {final_A1:10.0f}  |  확정 L1: {final_L1:12.6f}")
    print(f"   - 확정 A2: {final_A2:10.0f}  |  확정 L2: {final_L2:12.6f}")
    print(f"─"*70)
    print(f"  [이정량 및 보정치]")
    print(f"   - 최종 합계 이정량 (Σf') : {final_f_total:15.12f} m")
    print(f"   - 도면 보정 이동 거리   : {correction_dist:15.12f} m")
    print(f"═"*70)

try:
    run_s_curve_final_verified()
except Exception as e:
    print(f"❌ 오류 발생: {e}")