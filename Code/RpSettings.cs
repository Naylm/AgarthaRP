using System;

public sealed class RpSettings
{
	public int CharacterSlots { get; set; } = 3;
	public int LobbySlots { get; set; } = 16;
	public int DoorsPerResident { get; set; } = 3;
	public int DoorResalePercent { get; set; } = 50;
	private static RpSettings settings;
	public static RpSettings Current => settings ??= Load();

	private static RpSettings Load()
	{
		const string path = "darkrp-settings.json";
		RpSettings value;
		if ( FileSystem.Data.FileExists( path ) )
			value = FileSystem.Data.ReadJson<RpSettings>( path ) ?? throw new InvalidOperationException( "Configuration RP vide." );
		else
		{
			value = new();
			FileSystem.Data.WriteJson( path, value );
		}
		value.CharacterSlots = Math.Clamp( value.CharacterSlots, 1, 6 );
		value.LobbySlots = Math.Clamp( value.LobbySlots, 1, 64 );
		value.DoorsPerResident = Math.Clamp( value.DoorsPerResident, 0, 12 );
		value.DoorResalePercent = Math.Clamp( value.DoorResalePercent, 0, 100 );
		return value;
	}
}
