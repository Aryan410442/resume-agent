
"use client";

import { GoogleLogin } from "@react-oauth/google";
import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";

export default function GoogleSignIn() {
  const { loginWithGoogle } = useAuth();
  const router = useRouter();

  const handleSuccess = async (response: { credential?: string }) => {
    if (!response.credential) {
      console.error("Google did not return an ID token");
      return;
    }

    try {
      await loginWithGoogle(response.credential);
      router.push("/dashboard");
    } catch (error) {
      console.error("Google login failed:", error);
    }
  };

  return (
    <GoogleLogin
      onSuccess={handleSuccess}
      onError={() => console.error("Google Sign-In failed")}
    />
  );
}
