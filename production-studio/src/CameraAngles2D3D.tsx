import React from "react";
import {AbsoluteFill, interpolate, useCurrentFrame} from "remotion";

type Shot = {
  name: string;
  desc: string;
  angle: "wide" | "close" | "high" | "low" | "track" | "orbit";
  yaw: number;
  pitch: number;
  zoom: number;
  dolly?: number;
};

const shots: Shot[] = [
  {name: "نمای باز | Eye level", desc: "معرفی فضا و جایگاه شخصیت", angle: "wide", yaw: 0, pitch: 0, zoom: 1},
  {name: "نمای نزدیک | Dolly in", desc: "حرکت فیزیکی دوربین به سمت شخصیت؛ نه زوم", angle: "close", yaw: 0, pitch: 0, zoom: 1, dolly: 150},
  {name: "زاویه بالا | High angle", desc: "نمایش مسیر و رابطه شخصیت با محیط", angle: "high", yaw: 0, pitch: 28, zoom: 1.05},
  {name: "زاویه پایین | Low angle", desc: "تغییر حس مقیاس با حفظ طراحی تخت", angle: "low", yaw: 0, pitch: -22, zoom: 1.12},
  {name: "تعقیب جانبی | Tracking", desc: "دوربین همراه شخصیت؛ حرکت لایه‌ها با پارالاکس", angle: "track", yaw: -8, pitch: 0, zoom: 1.08},
  {name: "حرکت مداری | Orbit", desc: "چرخش محدود دید پیرامون صحنهٔ لایه‌بندی‌شده", angle: "orbit", yaw: 26, pitch: 5, zoom: 1.08}
];

const clamp = {extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const};

const Building: React.FC<{
  left: string;
  top: string;
  width: number;
  height: number;
  z: number;
  color: string;
  track: number;
}> = ({left, top, width, height, z, color, track}) => {
  const parallax = track * (1 + z / 420);
  return (
    <div style={{
      position: "absolute", left, top, width, height,
      transform: `translate3d(${parallax}px,0,${z}px)`,
      background: color, border: "3px solid rgba(255,255,255,.16)",
      boxShadow: "0 20px 35px rgba(0,0,0,.24)"
    }}>
      <div style={{display: "grid", gridTemplateColumns: "repeat(3,1fr)", gap: 12, padding: 16, height: "100%"}}>
        {Array.from({length: 9}, (_, i) => (
          <div key={i} style={{background: "rgba(255,220,145,.7)", borderRadius: 3, margin: 4}} />
        ))}
      </div>
    </div>
  );
};

const FlatCharacter: React.FC<{frame: number}> = ({frame}) => {
  const step = Math.sin(frame / 8) * 9;
  return (
    <div style={{
      position: "absolute", left: "43%", top: "47%", width: 180, height: 300,
      transform: "translate3d(0,0,110px)", transformStyle: "preserve-3d"
    }}>
      <div style={{position: "absolute", left: 34, top: 0, width: 112, height: 112, borderRadius: "50%", background: "#f3c49c", border: "5px solid #633f32"}}>
        <div style={{position: "absolute", left: 27, top: 42, width: 12, height: 15, borderRadius: "50%", background: "#1b2736"}} />
        <div style={{position: "absolute", right: 27, top: 42, width: 12, height: 15, borderRadius: "50%", background: "#1b2736"}} />
        <div style={{position: "absolute", left: 45, top: 72, width: 25, height: 9, borderBottom: "5px solid #9a4f49", borderRadius: "50%"}} />
        <div style={{position: "absolute", left: 5, top: -9, width: 100, height: 35, borderRadius: "55% 55% 20% 20%", background: "#553b2d"}} />
      </div>
      <div style={{position: "absolute", left: 23, top: 112, width: 134, height: 125, borderRadius: "32px 32px 18px 18px", background: "#f0a94e", border: "5px solid #8a572d"}} />
      <div style={{position: "absolute", left: 35, top: 226, width: 42, height: 70, background: "#315b87", borderRadius: 12, transform: `rotate(${step / 3}deg)`}} />
      <div style={{position: "absolute", left: 103, top: 226, width: 42, height: 70, background: "#315b87", borderRadius: 12, transform: `rotate(${-step / 3}deg)`}} />
    </div>
  );
};

export const CameraAngles2D3D: React.FC = () => {
  const frame = useCurrentFrame();
  const shotIndex = Math.min(5, Math.floor(frame / 90));
  const localFrame = frame - shotIndex * 90;
  const shot = shots[shotIndex];
  const yaw = interpolate(localFrame, [0, 90], [shot.yaw - 3, shot.yaw + 3], clamp);
  const scale = interpolate(localFrame, [0, 90], [shot.zoom * 0.98, shot.zoom], clamp);
  const dolly = interpolate(localFrame, [0, 90], [0, shot.dolly ?? 0], clamp);
  const tracking = shot.angle === "track" ? interpolate(localFrame, [0, 90], [0, -115], clamp) : 0;
  const orbitYaw = shot.angle === "orbit" ? yaw : shot.yaw;

  return (
    <AbsoluteFill style={{background: "linear-gradient(160deg,#102b42,#23546b 58%,#102334)", fontFamily: "Noto Naskh Arabic,serif", overflow: "hidden"}}>
      <div style={{position: "absolute", inset: 0, background: "radial-gradient(ellipse at 50% 40%,rgba(107,209,196,.25),transparent 60%)"}} />
      <div style={{position: "absolute", top: 48, left: 0, right: 0, textAlign: "center", fontSize: 30, color: "#d5f3ed", fontWeight: 800}}>
        نکته‌بین | آزمایش دانشنامهٔ دوربین
      </div>
      <div style={{position: "absolute", inset: "210px 0 360px", perspective: 1050, perspectiveOrigin: "50% 52%"}}>
        <div style={{
          position: "absolute", inset: 0, transformStyle: "preserve-3d",
          transform: `translateZ(${dolly}px) scale(${scale}) rotateX(${shot.pitch}deg) rotateY(${orbitYaw}deg)`
        }}>
          <div style={{
            position: "absolute", left: "-12%", top: "52%", width: "124%", height: 520,
            transform: `translate3d(${tracking * 0.45}px,0,-240px) rotateX(68deg)`,
            background: "repeating-linear-gradient(90deg,#294b59 0 3px,#315866 3px 110px)",
            borderTop: "5px solid rgba(238,211,154,.5)"
          }} />
          <Building left="4%" top="10%" width={230} height={390} z={-260} color="#31536b" track={tracking} />
          <Building left="70%" top="5%" width={250} height={420} z={-310} color="#3d6272" track={tracking} />
          <Building left="25%" top="22%" width={160} height={270} z={-150} color="#426b78" track={tracking} />
          <div style={{position: "absolute", left: "8%", top: "64%", width: 850, height: 22, background: "#e2b875", transform: `translate3d(${tracking * 0.8}px,0,-80px) rotateX(76deg)`, opacity: 0.8}} />
          <FlatCharacter frame={frame} />
        </div>
      </div>
      <div style={{position: "absolute", bottom: 154, left: 44, right: 44, textAlign: "center", padding: "22px 18px", borderRadius: 26, background: "rgba(4,17,29,.9)", border: "1px solid rgba(122,214,199,.55)"}}>
        <div style={{fontSize: 39, color: "#f3c578", fontWeight: 900, lineHeight: 1.6}}>{shot.name}</div>
        <div style={{fontSize: 27, color: "#f4f7f8", marginTop: 8, lineHeight: 1.6}}>{shot.desc}</div>
      </div>
      <div style={{position: "absolute", bottom: 60, left: 0, right: 0, textAlign: "center", fontSize: 21, color: "#b9d1da"}}>
        ۱۸ ثانیه • شخصیت ۲بعدی ثابت • محیط ۳بعدی لایه‌بندی‌شده
      </div>
    </AbsoluteFill>
  );
};
