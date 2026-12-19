import type { ButtonHTMLAttributes } from "react";
import { joinClassNames } from "@/lib/utils";

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary";
};

export function Button({
  className,
  variant = "primary",
  ...props
}: ButtonProps) {
  return (
    <button
      className={joinClassNames("button", variant === "primary" ? "button-dark" : "button-outline", className)}
      {...props}
    />
  );
}
