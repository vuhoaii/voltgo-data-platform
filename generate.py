"""VoltGo | Bộ sinh ba nguồn dữ liệu mẫu, giờ Việt Nam, Python 3.10+."""

import argparse
import csv
import json
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

VN = timezone(timedelta(hours=7))
BASE = date(2026, 12, 21)
TICKS = 8640  # 24 giờ, mỗi 10 giây một mốc
# tên, kWh giao cho xe theo 5 phiên, 4 tải nội bộ, chênh lệch mô phỏng (kWh)
SITES = {
    "ST001": ("Hà Đông", (100, 80, 70, 90, 110), (15, 5, 10, 5), 15),
    "ST002": ("Cầu Giấy", (40, 30, 30, 40, 30), (10, 2, 5, 3), 10),
    "ST003": ("Thanh Xuân", (50, 40, 30, 40, 40), (10, 2, 5, 3), 80),
}
HOURS = (7, 8, 10, 13, 15)
PORTS = (1, 2, 1, 3, 2)
DEVICES = ("AIR_CONDITIONER", "CAMERA", "LIGHTING", "COMPUTER")


def model(day, station):
    # Biến động nhẹ theo tuần. Ngày gốc giữ nguyên số liệu của bài học.
    _, energies, loads, gap = SITES[station]
    offset = (day - BASE).days
    weeks, weekday = divmod(offset, 7)
    daily = sum(energies) + sum(loads) + gap
    opening = (
        int(station[-1]) * 15000
        + offset * daily
        + weeks * 21
        + weekday * (weekday - 1) // 2
    )
    return opening, (energies[0] + weekday, *energies[1:]), loads, gap


def meter_events(day, dirty=False, first_tick=0):
    """Phân bổ điện sạc đúng giờ diễn ra phiên. Tải phụ và phần dư trải đều."""
    start = datetime.combine(day, datetime.min.time(), VN)
    sites = {sid: model(day, sid) for sid in SITES}
    for tick in range(first_tick, TICKS + 1):
        now = start + timedelta(seconds=10 * tick)
        for sid, (opening, energies, loads, gap) in sites.items():
            if dirty and sid == "ST002" and tick == TICKS:
                continue  # Mất chỉ số chốt ngày
            # Tính theo Wh nguyên để tránh cộng dồn sai số số thực.
            delivered = sum(
                kwh * 1000 * min(360, max(0, tick - hour * 360)) // 360
                for hour, kwh in zip(HOURS, energies)
            )
            other = (sum(loads) + gap) * 1000 * tick // TICKS
            event = {
                "event_id": f"{sid}-{now:%Y%m%d%H%M%S}",
                "station_id": sid,
                "meter_id": "MT" + sid[2:],
                "timestamp": now.isoformat(),
                "meter_kwh": opening + (delivered + other) / 1000,
                "voltage_v": 380,
                "status": "ONLINE",
            }
            yield event
            if dirty and sid == "ST001" and tick == 3600:
                yield event.copy()  # Gửi lại cùng event_id


def save_csv(path, columns, rows):
    encoding = "utf-8-sig" if path.name == "report.csv" else "utf-8"
    with path.open("w", encoding=encoding, newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(columns.split())
        writer.writerows(rows)


def generate(day, dirty=False, root=Path("data")):
    folder = root / f"{day}_{'dirty' if dirty else 'clean'}"
    db = folder / "csms"
    db.mkdir(parents=True, exist_ok=True)
    start = datetime.combine(day, datetime.min.time(), VN)
    chargers, ports, sessions, internal = [], [], [], []
    for i, (sid, site) in enumerate(SITES.items()):
        _, energies, loads, _ = model(day, sid)
        for j, power in enumerate((120, 150, 120), 1):
            number = 3 * i + j
            chargers.append((f"CH{number:03}", sid, power, "DC"))
            ports.append((f"P{number:03}", f"CH{number:03}", "AVAILABLE"))
        for j, (hour, port, energy) in enumerate(zip(HOURS, PORTS, energies), 1):
            begin = start + timedelta(hours=hour)
            end = begin + timedelta(hours=1)
            sessions.append(
                (
                    f"SES-{day:%Y%m%d}-{sid}-{j}",
                    f"P{3 * i + port:03}",
                    begin.isoformat(),
                    end.isoformat(),
                    energy,
                    "COMPLETED",
                )
            )
        if not (dirty and sid == "ST003"):
            internal.extend(
                (day, sid, device, kwh) for device, kwh in zip(DEVICES, loads)
            )
    save_csv(
        db / "stations.csv",
        "station_id station_name city status",
        [(sid, s[0], "Hà Nội", "ACTIVE") for sid, s in SITES.items()],
    )
    save_csv(
        db / "chargers.csv", "charger_id station_id power_kw charger_type", chargers
    )
    save_csv(db / "charging_ports.csv", "port_id charger_id status", ports)
    save_csv(
        db / "charging_sessions.csv",
        "session_id port_id start_time end_time energy_kwh status",
        sessions,
    )
    save_csv(
        folder / f"internal_consumption_{day:%Y%m%d}.csv",
        "record_date station_id device_type energy_kwh",
        internal,
    )
    with (folder / "meter.jsonl").open("w", encoding="utf-8") as out:
        for event in meter_events(day, dirty):
            print(json.dumps(event, separators=(",", ":")), file=out)
    return folder


def stream(day, dirty, interval, days):
    # Phát lại từng nhóm 3 thiết bị. Không phát trùng nửa đêm khi chuyển ngày.
    n = 0
    previous = None
    while days == 0 or n < days:
        current = day + timedelta(days=n)
        folder = generate(current, dirty)
        print(f"Đã tạo {folder}", file=sys.stderr)
        start = datetime.combine(current, datetime.min.time(), VN).isoformat()
        with (folder / "meter.jsonl").open(encoding="utf-8") as source:
            for line in source:
                event = json.loads(line)
                timestamp = event["timestamp"]
                if (
                    n
                    and timestamp == start
                    and not (dirty and event["station_id"] == "ST002")
                ):
                    continue
                if previous and timestamp != previous:
                    time.sleep(interval)
                print(line.rstrip(), flush=True)
                previous = timestamp
        n += 1


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--date", type=date.fromisoformat, default=BASE)
    p.add_argument("--dirty", action="store_true", help="Chèn ba lỗi có chủ đích")
    p.add_argument("--days", type=int, default=None, help="Số ngày mô phỏng")
    p.add_argument("--stream", action="store_true", help="Phát lại JSON qua stdout")
    p.add_argument("--interval", type=float, default=10, help="Giây chờ giữa hai mốc")
    args = p.parse_args()
    if args.interval < 0 or (args.days is not None and args.days < 1):
        p.error("Cần --days >= 1 và --interval >= 0")
    if args.stream:
        try:
            stream(args.date, args.dirty, args.interval, args.days or 0)
        except KeyboardInterrupt:
            pass
    else:
        for n in range(args.days or 1):
            print(generate(args.date + timedelta(days=n), args.dirty))
