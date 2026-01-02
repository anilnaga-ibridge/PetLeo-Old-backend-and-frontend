import appConfig from "@/services/appConfig";
import axios from "axios";

export const FindAndFetchUserPlans = async (data) => {
  try {
    // Get token from storage
    let accessToken;

    const rawToken = localStorage.getItem("accessToken");
    
    if (!rawToken) {
      throw new Error("No access token found");
    }

    // Parse token (handle cases where it's stored as JSON string)
    try {
      accessToken = JSON.parse(rawToken);
      
    } catch (e) {
      accessToken = rawToken; // If it's not JSON, use directly
    }
    const response = await axios.post(
      
      `/api/auth/ServiceProvider/find/UserPlan/?userId=${appConfig.USER_ID}`,
      {},
    {
      headers: {
        Authorization: `Bearer ${accessToken}`,
        "Content-Type": "application/json"
      }
    }
  );
    return response;
  } catch (error) {
    return error;
  }
};
