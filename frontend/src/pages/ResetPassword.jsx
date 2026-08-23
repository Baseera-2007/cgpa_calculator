import { useState } from "react";
import { useNavigate } from "react-router-dom";

import {
  Paper,
  Typography,
  TextField,
  Button,
  Box,
} from "@mui/material";

function ResetPassword() {
  const navigate = useNavigate();

  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!newPassword || !confirmPassword) {
      alert("Please fill in both password fields.");
      return;
    }

    if (newPassword !== confirmPassword) {
      alert("Passwords do not match.");
      return;
    }

    if (newPassword.length < 6) {
      alert("Password must be at least 6 characters long.");
      return;
    }

    const email = sessionStorage.getItem("resetEmail");

    if (!email) {
      alert("Email information is missing. Please start again.");
      navigate("/forgot-password");
      return;
    }

    try {
      setLoading(true);

      const response = await fetch(
        "http://127.0.0.1:8000/reset-password",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            email: email,
            new_password: newPassword,
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        alert(data.detail || "Unable to reset password.");
        return;
      }

      alert("Password reset successfully!");

      sessionStorage.removeItem("resetEmail");

      navigate("/");

    } catch (error) {
      console.error("Reset Password Error:", error);
      alert("Unable to connect to the server.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box
      sx={{
        minHeight: "100vh",
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        backgroundColor: "#f8fafc",
        px: 2,
      }}
    >
      <Paper
        elevation={3}
        sx={{
          width: 430,
          maxWidth: "100%",
          p: { xs: 3, sm: 4 },
          borderRadius: 3,
          backgroundColor: "#ffffff",
          border: "1px solid #e5edf8",
        }}
      >
        <Typography
          variant="h4"
          align="center"
          sx={{
            color: "#1e3a8a",
            fontWeight: 700,
            mb: 1,
          }}
        >
          Reset Password
        </Typography>

        <Typography
          align="center"
          sx={{
            color: "#64748b",
            fontSize: "0.95rem",
            mb: 3,
          }}
        >
          Create a new password for your account
        </Typography>

        <Box component="form" onSubmit={handleSubmit}>

          <TextField
            fullWidth
            label="New Password"
            type="password"
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            required
            sx={{
              mb: 2,
              "& .MuiOutlinedInput-root": {
                borderRadius: 2,
                backgroundColor: "#fbfdff",
              },
            }}
          />

          <TextField
            fullWidth
            label="Confirm New Password"
            type="password"
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            required
            sx={{
              mb: 2,
              "& .MuiOutlinedInput-root": {
                borderRadius: 2,
                backgroundColor: "#fbfdff",
              },
            }}
          />

          <Button
            fullWidth
            variant="contained"
            type="submit"
            disabled={loading}
            sx={{
              mt: 1,
              py: 1.4,
              borderRadius: 2,
              backgroundColor: "#2563eb",
              fontWeight: 600,
              fontSize: "1rem",
              textTransform: "none",
              boxShadow: "none",
              "&:hover": {
                backgroundColor: "#1d4ed8",
                boxShadow: "none",
              },
            }}
          >
            {loading ? "Resetting..." : "Reset Password"}
          </Button>

        </Box>
      </Paper>
    </Box>
  );
}

export default ResetPassword;