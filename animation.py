
from manim import *
import numpy as np


class MathVideo(Scene):
    def construct(self):
        # --------------------------------------------------
        # CONFIGURATION
        # --------------------------------------------------
        R = 3.0
        r = 1.0
        d = 2.0

        scale = 0.78
        theta_max = TAU

        center = UP * 0.65

        def rolling_center(t):
            return center + scale * np.array([
                (R - r) * np.cos(t),
                (R - r) * np.sin(t),
                0
            ])

        def tracing_point(t):
            return center + scale * np.array([
                (R - r) * np.cos(t)
                + d * np.cos((R - r) / r * t),

                (R - r) * np.sin(t)
                - d * np.sin((R - r) / r * t),

                0
            ])

        # --------------------------------------------------
        # FIXED CIRCLE
        # --------------------------------------------------
        fixed_circle = Circle(
            radius=R * scale,
            color=GREY_B,
            stroke_width=2
        ).move_to(center)

        center_orbit = DashedVMobject(
            Circle(
                radius=(R - r) * scale,
                color=GREY_B,
                stroke_width=1.5
            ).move_to(center),
            num_dashes=40
        )

        center_orbit.set_stroke(opacity=0.35)

        origin = Dot(
            center,
            radius=0.065,
            color=WHITE
        )

        # --------------------------------------------------
        # HYPOCYCLOID
        # --------------------------------------------------
        curve = ParametricFunction(
            lambda t: tracing_point(t),
            t_range=[0, theta_max],
            color=BLUE,
            stroke_width=5
        )

        curve.set_color_by_gradient(
            BLUE,
            TEAL,
            GREEN,
            YELLOW,
            BLUE
        )

        # --------------------------------------------------
        # ROLLING MECHANISM
        # --------------------------------------------------
        progress = ValueTracker(0)

        rolling_circle = always_redraw(
            lambda: Circle(
                radius=r * scale,
                color=ORANGE,
                stroke_width=3
            ).move_to(
                rolling_center(progress.get_value())
            )
        )

        rolling_center_dot = always_redraw(
            lambda: Dot(
                rolling_center(progress.get_value()),
                radius=0.055,
                color=ORANGE
            )
        )

        tracing_arm = always_redraw(
            lambda: Line(
                rolling_center(progress.get_value()),
                tracing_point(progress.get_value()),
                color=YELLOW,
                stroke_width=2.5
            )
        )

        tracing_glow = always_redraw(
            lambda: Dot(
                tracing_point(progress.get_value()),
                radius=0.16,
                color=YELLOW
            ).set_opacity(0.22)
        )

        tracing_dot = always_redraw(
            lambda: Dot(
                tracing_point(progress.get_value()),
                radius=0.075,
                color=YELLOW
            )
        )

        # --------------------------------------------------
        # EQUATIONS
        # --------------------------------------------------
        equation_x = MathTex(
            r"x(t)=2\cos(t)+2\cos(2t)",
            font_size=38,
            color=WHITE
        )

        equation_y = MathTex(
            r"y(t)=2\sin(t)-2\sin(2t)",
            font_size=38,
            color=WHITE
        )

        equations = VGroup(
            equation_x,
            equation_y
        ).arrange(
            DOWN,
            buff=0.18
        )

        equations.move_to(DOWN * 3.85)

        # --------------------------------------------------
        # ANIMATION
        # --------------------------------------------------

        self.play(
            Create(fixed_circle),
            Create(center_orbit),
            FadeIn(origin),
            run_time=1.8
        )

        self.add(
            rolling_circle,
            rolling_center_dot,
            tracing_arm,
            tracing_glow,
            tracing_dot
        )

        self.wait(0.4)

        self.play(
            Create(curve),
            progress.animate.set_value(theta_max),
            run_time=9,
            rate_func=linear
        )

        self.play(
            FadeIn(equations, shift=UP * 0.2),
            run_time=1.8
        )

        self.play(
            Indicate(curve, scale_factor=1.015),
            run_time=1.2
        )

        self.wait(1.5)
