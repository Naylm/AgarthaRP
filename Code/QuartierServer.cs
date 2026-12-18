using System.Threading.Tasks;
using Sandbox.Network;

public sealed class QuartierServer : Component, Component.INetworkListener
{
	[Property] public GameObject PlayerTemplate { get; set; }
	[Property] public List<GameObject> SpawnPoints { get; set; } = new();
	private int nextSpawn;

	protected override async Task OnLoad()
	{
		if ( Scene.IsEditor || Networking.IsActive )
			return;

		DoorDeeds.Reset();
		await Task.DelayRealtimeSeconds( 0.1f );
		if ( !Networking.IsActive )
		{
			Networking.CreateLobby( new LobbyConfig
			{
				Name = "Quartier RP",
				MaxPlayers = RpSettings.Current.LobbySlots,
				Privacy = LobbyPrivacy.FriendsOnly,
				DestroyWhenHostLeaves = true
			} );
		}
	}

	public void OnActive( Connection connection )
	{
		if ( !Networking.IsHost || !PlayerTemplate.IsValid() || SpawnPoints.Count == 0 )
			return;

		connection.CanSpawnObjects = false;
		connection.CanRefreshObjects = false;
		connection.CanDestroyObjects = false;
		var spawn = SpawnPoints[nextSpawn++ % SpawnPoints.Count];
		var player = PlayerTemplate.Clone( spawn.WorldTransform, startEnabled: false, name: connection.DisplayName );
		var dresser = player.Components.Get<Dresser>( FindMode.EverythingInSelf );
		if ( dresser.IsValid() )
			dresser.Source = Dresser.ClothingSource.Manual;
		var job = player.Components.Create<PlayerJob>();
		player.Components.Create<PlayerGear>();
		player.Components.Create<ResidentRegistry>();
		if ( player.NetworkSpawn( connection ) )
			job.Initialize( connection );
	}
}
